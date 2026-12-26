"""Latar 1680x960: toko bab 1-3 dan layar judul. 100 px = 1 satuan.
Area aman 1280x720: x -6.4..6.4, z 1.2..8.4.
blender --background --factory-startup --python latar.py -- [folder|-] [awalan nama ...]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from umum import *

OL = 0.018  # garis lebih tipis daripada benda yang bisa diketuk
_mats = {}


def _mix(h, other, t):
    return "".join("%02X" % round(int(h[i:i + 2], 16) * (1 - t) + int(other[i:i + 2], 16) * t) for i in (0, 2, 4))


def M(h):
    """Material latar: tiga nada yang berdekatan (kontras rendah)."""
    if h not in _mats:
        _mats[h] = toon(h, _mix(h, "1B1230", 0.22), _mix(h, "FFF0DC", 0.10))
    return _mats[h]


def E(h):
    """Warna rata (langit, cahaya)."""
    key = "e" + h
    if key not in _mats:
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        n = m.node_tree.nodes
        n.clear()
        em = n.new("ShaderNodeEmission")
        em.inputs[0].default_value = lin(h)
        m.node_tree.links.new(em.outputs[0], n.new("ShaderNodeOutputMaterial").inputs[0])
        _mats[key] = m
    return _mats[key]


# -------- bentuk 2D; layer: makin besar makin dekat kamera
def poly(pts, mat, layer, ol=OL, bevel=0.0, depth=0.04):
    return prism(pts, depth, (0, -layer * 0.1, 0), mat, outline=ol, bevel=bevel)


def rrect(x0, x1, z0, z1, r, mat, layer, ol=OL, bevel=0.03):
    pts = []
    for cx, cz, a0 in ((x1 - r, z0 + r, 270), (x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180)):
        pts += [(cx + r * math.cos(math.radians(a0 + i * 15)), cz + r * math.sin(math.radians(a0 + i * 15)))
                for i in range(7)]
    return poly(pts, mat, layer, ol, bevel)


def rect(x0, x1, z0, z1, mat, layer, ol=OL):
    return poly([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], mat, layer, ol)


def disc(x, z, r, mat, layer, ol=OL, n=40, sz=1.0, a0=0, a1=360):
    pts = [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), z + r * sz * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
           for i in range(n + (a1 - a0 < 360))]
    return poly(pts, mat, layer, ol)


def star4(x, z, r, mat, layer, ol=0.0):
    pts = [(x + (r if i % 2 == 0 else r * 0.25) * math.cos(math.pi / 2 + i * math.pi / 4),
            z + (r if i % 2 == 0 else r * 0.25) * math.sin(math.pi / 2 + i * math.pi / 4)) for i in range(8)]
    return poly(pts, mat, layer, ol)


def line(pts, r, mat, layer, ol=0.0, taper=None):
    return tube([(x, -layer * 0.1 - 0.03, z) for x, z in pts], r, mat, ol, taper)


def vase(prof, x, z, mat, layer, s=1.0, ol=OL):
    return lathe([(r * s, h * s) for r, h in prof], (x, -layer * 0.1 - 0.2, z), mat, ol, 32)


# -------- perabot latar
def bottle(x, z, color, kind, s=1.0, layer=4):
    profs = ([(0, 0), (0.24, 0.02), (0.3, 0.2), (0.26, 0.4), (0.1, 0.5), (0.09, 0.65), (0, 0.66)],
             [(0, 0), (0.2, 0.02), (0.22, 0.5), (0.09, 0.62), (0.09, 0.78), (0, 0.79)],
             [(0, 0), (0.18, 0.02), (0.34, 0.16), (0.18, 0.34), (0.08, 0.4), (0.08, 0.55), (0, 0.56)])
    p = profs[kind % 3]
    vase(p, x, z, M(color), layer, s)
    top = p[-1][1]
    vase([(0, 0), (0.07, 0.0), (0.09, 0.14), (0, 0.15)], x, z + (top - 0.03) * s, M("8A6248"), layer, s, 0.012)
    line([(x - 0.12 * s, z + 0.12 * s), (x - 0.13 * s, z + 0.3 * s)], 0.022 * s, M("E8DFF0"), layer + 4)


def jar(x, z, color, s=1.0, layer=4):
    vase([(0, 0), (0.3, 0.02), (0.34, 0.12), (0.34, 0.45), (0.24, 0.55), (0, 0.56)], x, z, M(color), layer, s)
    vase([(0, 0.54), (0.27, 0.55), (0.27, 0.68), (0, 0.7)], x, z, M("7C5A4A"), layer, s)
    rrect(x - 0.18 * s, x + 0.18 * s, z + 0.16 * s, z + 0.36 * s, 0.05 * s, M("BFAE98"), layer + 5, 0.01)


def shelf(x0, x1, z, layer=3):
    for x in (x0 + 0.3, x1 - 0.3):
        poly([(x - 0.08, z - 0.5), (x + 0.08, z - 0.5), (x + 0.08, z), (x - 0.08, z)], M("4E3038"), layer)
        line([(x - 0.02, z - 0.45), (x + 0.28, z - 0.12)], 0.05, M("4E3038"), layer, 0.012)
    rrect(x0, x1, z - 0.14, z + 0.08, 0.06, M("7A5040"), layer + 2)


def goods(x0, x1, z, colors, seed, s=1.0):
    rnd = random.Random(seed)
    x = x0 + 0.35
    while x < x1 - 0.25:
        k = rnd.randrange(4)
        c = rnd.choice(colors)
        if k == 3:
            jar(x, z + 0.07, c, s * rnd.uniform(0.85, 1.05))
        else:
            bottle(x, z + 0.07, c, k, s * rnd.uniform(0.9, 1.2))
        x += rnd.uniform(0.62, 0.85) * s


def lantern(x, z, glow, body, top=9.7, s=1.0, layer=6):
    line([(x, top), (x, z + 0.5 * s)], 0.025, M("2C2036"), layer)
    disc(x, z, 0.85 * s, E(_mix(glow, body, 0.8)), layer - 4.5, 0)
    disc(x, z, 0.6 * s, E(_mix(glow, body, 0.65)), layer - 4.3, 0)
    rrect(x - 0.3 * s, x + 0.3 * s, z - 0.38 * s, z + 0.38 * s, 0.16 * s, E(glow), layer)
    for dx in (-0.14, 0.14):
        line([(x + dx * s, z - 0.35 * s), (x + dx * s, z + 0.35 * s)], 0.022 * s, M("4A3346"), layer + 1)
    for dz in (-0.42, 0.42):
        rrect(x - 0.36 * s, x + 0.36 * s, z + (dz - 0.09) * s, z + (dz + 0.09) * s, 0.04 * s, M("4A3346"), layer + 2)


def bricks(colors, mortar, z0, z1, seed, bw=1.5, bh=0.62, x0=-8.4, x1=8.4):
    rnd = random.Random(seed)
    rect(-8.8, 8.8, -0.2, 9.8, M(mortar), 0, 0)
    z, row = z0, 0
    while z < z1:
        x = x0 - (bw / 2 if row % 2 else 0)
        while x < x1:
            w = bw * rnd.uniform(0.85, 1.15)
            rrect(x + 0.04, x + w - 0.04, z + 0.04, z + bh - 0.04, 0.12, M(rnd.choice(colors)), 0.5, 0.012)
            x += w
        z += bh
        row += 1


def floor(colors, top, seed, planks=True):
    rnd = random.Random(seed)
    rect(-8.8, 8.8, -0.3, top, M(colors[0]), 2)
    if planks:
        z, row = -0.1, 0
        while z < top - 0.1:
            x = -8.8 - rnd.uniform(0, 2)
            while x < 8.8:
                w = rnd.uniform(2.2, 3.6)
                rrect(x, x + w - 0.04, z, min(z + 0.5, top - 0.06) - 0.03, 0.05, M(rnd.choice(colors)), 2.3, 0.01)
                x += w
            z += 0.5
    else:
        z, row = -0.1, 0
        while z < top - 0.2:
            x = -8.8 + (0.4 if row % 2 else 0)
            while x < 8.8:
                w = rnd.uniform(0.7, 1.15)
                rrect(x, x + w - 0.08, z, z + 0.36, 0.17, M(rnd.choice(colors)), 2.3, 0.01)
                x += w
            z += 0.42
            row += 1
    rrect(-8.8, 8.8, top - 0.1, top + 0.18, 0.05, M(colors[-1]), 3)


def arch(x, z0, z1, w):
    r = w / 2
    return [(x - r, z0), (x + r, z0)] + [(x + r * math.cos(math.radians(a)), z1 - r + r * math.sin(math.radians(a)))
                                         for a in range(0, 181, 9)]


def window(x, z0, z1, w, sky, extra, frame="6E4A3E"):
    poly(arch(x, z0 - 0.22, z1 + 0.24, w + 0.5), M(frame), 2, OL, 0.06)
    poly(arch(x, z0, z1, w), E(sky), 3)
    extra()
    line([(x, z0), (x, z1)], 0.07, M(frame), 8, 0.012)
    line([(x - w / 2, z0 + (z1 - z0) * 0.55), (x + w / 2, z0 + (z1 - z0) * 0.55)], 0.07, M(frame), 8, 0.012)
    rrect(x - w / 2 - 0.45, x + w / 2 + 0.45, z0 - 0.38, z0 - 0.1, 0.08, M(frame), 9)


def cloud(x, z, s, color, layer=4):
    for dx, dz, r in ((-0.4, 0, 0.3), (0, 0.16, 0.42), (0.45, 0, 0.32)):
        disc(x + dx * s, z + dz * s, r * s, E(color), layer, 0)
    rrect(x - 0.68 * s, x + 0.75 * s, z - 0.3 * s, z + 0.05 * s, 0.15 * s, E(color), layer + 0.2, 0, 0)


def plant(x, z, s, leaf, pot, kind=0, layer=5):
    vase([(0, 0), (0.42, 0.02), (0.56, 0.7), (0.64, 0.72), (0.64, 0.86), (0, 0.87)], x, z, M(pot), layer, s)
    if kind == 0:  # daun lebar
        for ang, ln in ((-55, 1.3), (-25, 1.7), (5, 1.95), (32, 1.6), (62, 1.25)):
            a = math.radians(ang)
            d, n = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
            pts = [(x + s * (d[0] * ln * t + n[0] * w), z + 0.82 * s + s * (d[1] * ln * t + n[1] * w))
                   for t, w in [(i / 8, 0.26 * math.sin(math.pi * i / 8)) for i in range(9)]
                   + [(i / 8, -0.26 * math.sin(math.pi * i / 8)) for i in range(7, 0, -1)]]
            poly(pts, M(leaf), layer + 2 + abs(ang) * -0.01 + 0.7)
    else:  # tanaman aneh: sulur bermata bulat
        for dx, h, c in ((-0.5, 1.6, "A8607C"), (0.1, 2.2, "B07A50"), (0.55, 1.35, "7E68A8")):
            line([(x, z + 0.8 * s), (x + dx * 0.3 * s, z + (0.8 + h * 0.5) * s), (x + dx * s, z + (0.8 + h * 0.8) * s),
                  (x + dx * 1.2 * s, z + (0.8 + h) * s)], 0.08 * s, M(leaf), layer + 2, 0.015, [1.3, 1, 0.8, 0.6])
            disc(x + dx * 1.2 * s, z + (0.8 + h) * s, 0.3 * s, M(c), layer + 4)
            disc(x + dx * 1.2 * s, z + (0.8 + h) * s, 0.11 * s, M("E8DCC8"), layer + 5, 0.01)


def bunting(x0, x1, z, sag, colors, n, layer=7):
    pts = [(x0 + (x1 - x0) * i / 24, z - sag * 4 * (i / 24) * (1 - i / 24)) for i in range(25)]
    line(pts, 0.025, M("2C2036"), layer)
    for k in range(n):
        t = (k + 0.5) / n
        x, zz = x0 + (x1 - x0) * t, z - sag * 4 * t * (1 - t)
        poly([(x - 0.24, zz - 0.02), (x + 0.24, zz - 0.02), (x, zz - 0.55)], M(colors[k % len(colors)]), layer + 1)


# -------- latar
def bg_shop_ch1():
    bricks(("6F6684", "766D8A", "675E7C", "7C7188"), "4C4462", 2.4, 9.8, 3)
    floor(("6B4642", "74504A", "63403F", "85584A"), 2.4, 5)
    rrect(-8.8, 8.8, 8.85, 9.8, 0.05, M("62403C"), 6)
    for x in (-6.9, 0.0, 6.9):
        rrect(x - 0.22, x + 0.22, 8.4, 9.0, 0.08, M("55363A"), 6.5)

    def day():
        cloud(-0.55, 6.6, 0.9, "C4DCE4")
        cloud(0.8, 5.6, 0.65, "C4DCE4")
        disc(0.75, 7.0, 0.38, E("F2DC9A"), 3.6, 0)
        disc(-0.7, 3.95, 1.3, E("7FA886"), 4.5, 0, 24, 0.75, 0, 180)
        disc(0.75, 3.95, 1.25, E("6C9678"), 5, 0, 24, 0.62, 0, 180)

    window(0.0, 4.2, 7.9, 3.2, "93BCD0", day)
    colors = ("7B9E72", "A85E72", "6C7FB0", "B8955A", "8A6FA8", "5C9A98")
    for i, z in enumerate((6.55, 4.7)):
        shelf(-6.3, -2.8, z)
        goods(-6.3, -2.8, z, colors, 11 + i)
        shelf(2.8, 6.3, z)
        goods(2.8, 6.3, z, colors, 21 + i)
    lantern(-2.25, 7.55, "E8B864", "766D8A", s=0.8)
    lantern(2.25, 7.55, "E8B864", "766D8A", s=0.8)
    plant(-7.55, 2.45, 1.0, "57806A", "97604E")
    plant(7.55, 2.45, 1.0, "57806A", "97604E")
    # ramuan tanaman kering tergantung
    for x in (-5.4, -4.6, 4.6, 5.4):
        line([(x, 8.9), (x, 8.3)], 0.02, M("3A2A30"), 6)
        for dx in (-0.2, 0, 0.2):
            line([(x, 8.35), (x + dx, 7.75)], 0.07, M("7A8A62"), 7, 0.012, [0.4, 1.3])


def bg_shop_ch2():
    rect(-8.8, 8.8, -0.2, 9.8, M("80586A"), 0, 0)
    for k in range(-9, 10):  # panel kayu tegak
        rrect(k * 0.95 - 0.44, k * 0.95 + 0.44, 2.4, 4.2, 0.08, M("70464E"), 0.6, 0.012)
        star4(k * 0.95, 5.3 + (k % 2) * 1.1, 0.14, M("8E6676"), 0.4)
        star4(k * 0.95 + 0.47, 7.0 + (k % 2) * 0.7, 0.09, M("8E6676"), 0.4)
    rrect(-8.8, 8.8, 4.2, 4.45, 0.05, M("95624E"), 1)
    floor(("5E3C48", "68434C", "573846", "7C5048"), 2.4, 8)
    rrect(-8.8, 8.8, 9.0, 9.8, 0.05, M("5A3844"), 6)

    def evening():
        disc(0, 5.15, 0.85, E("F0C070"), 3.5, 0)
        cloud(-0.8, 6.7, 0.75, "C87870")
        cloud(0.85, 6.0, 0.6, "C87870")
        for x, w, h in ((-1.45, 0.9, 0.7), (-0.5, 0.8, 1.05), (0.4, 1.0, 0.6), (1.3, 0.85, 0.9)):
            rect(x - w / 2, x + w / 2, 4.2, 4.2 + h, E("5E3A5A"), 5, 0)
            poly([(x - w / 2 - 0.1, 4.2 + h), (x + w / 2 + 0.1, 4.2 + h), (x, 4.2 + h + 0.5)], E("4A2C4C"), 5.3, 0)

    window(0.0, 4.2, 7.7, 3.4, "D98A62", evening, "634048")
    bunting(-6.6, 0, 8.95, 0.7, ("A85468", "C09256", "5A8C8A", "8064A0"), 9)
    bunting(0, 6.6, 8.95, 0.7, ("A85468", "C09256", "5A8C8A", "8064A0"), 9)
    # spanduk makhluk ajaib
    for x, cloth, kind in ((-3.45, "4C6E80", 0), (3.45, "8A4A62", 1)):
        rrect(x - 0.95, x + 0.95, 7.65, 7.85, 0.08, M("63403A"), 4)
        poly([(x - 0.8, 7.7), (x + 0.8, 7.7), (x + 0.8, 5.2), (x, 4.7), (x - 0.8, 5.2)], M(cloth), 3)
        fg = M("D6C4A8")
        if kind == 0:  # naga kecil
            disc(x - 0.05, 6.25, 0.42, fg, 4, sz=0.85)
            disc(x + 0.28, 6.7, 0.27, fg, 4.4)
            poly([(x - 0.3, 6.45), (x - 0.7, 7.25), (x - 0.35, 7.05), (x - 0.2, 7.3), (x + 0.02, 6.6)], fg, 3.8)
            line([(x - 0.35, 6.1), (x - 0.62, 5.8), (x - 0.35, 5.55), (x + 0.1, 5.65)], 0.09, fg, 4.2, 0.012, [1.4, 1, 0.7, 0.2])
            for dx in (0.18, 0.4):
                poly([(x + dx - 0.07, 6.9), (x + dx + 0.07, 6.9), (x + dx + 0.03, 7.2)], fg, 3.9)
            disc(x + 0.36, 6.75, 0.055, M("33233C"), 6, 0)
        else:  # burung hantu
            disc(x, 6.15, 0.55, fg, 4, sz=1.15)
            for sx in (-1, 1):
                poly([(x + sx * 0.5, 6.5), (x + sx * 0.52, 7.15), (x + sx * 0.1, 6.75)], fg, 3.8)
                disc(x + sx * 0.23, 6.4, 0.21, M("8A4A62"), 5, 0.012)
                disc(x + sx * 0.23, 6.4, 0.09, M("33233C"), 6, 0)
            poly([(x - 0.1, 6.15), (x + 0.1, 6.15), (x, 5.9)], M("C09256"), 5, 0.012)
    for x0, x1 in ((-7.9, -5.0), (5.0, 7.9)):
        shelf(x0, x1, 6.3)
        goods(x0, x1, 6.3, ("8E5E9E", "B06A58", "5C8C7E", "B08C50", "6A70A8"), int(x0 * 3) % 97)
    plant(-6.95, 2.45, 1.15, "4F7A68", "7A5478", 1)
    plant(6.95, 2.45, 1.15, "4F7A68", "7A5478", 1)
    plant(-5.2, 2.45, 0.7, "57806A", "97604E")
    plant(5.2, 2.45, 0.7, "57806A", "97604E")


def night_sky(seed, top="241C46", mid="30265A", low="41306A", n=70, zmin=4.5):
    rect(-8.8, 8.8, -0.2, 9.8, E(top), 0, 0)
    rect(-8.8, 8.8, -0.2, 6.9, E(mid), 0.1, 0)
    rect(-8.8, 8.8, -0.2, 4.9, E(low), 0.2, 0)
    rnd = random.Random(seed)
    for _ in range(n):
        x, z = rnd.uniform(-8.3, 8.3), rnd.uniform(zmin, 9.4)
        if rnd.random() < 0.3:
            star4(x, z, rnd.uniform(0.08, 0.18), E("D8CC9C"), 0.4)
        else:
            disc(x, z, rnd.uniform(0.018, 0.035), E("B4ACD4"), 0.4, 0, 10)


def moon(x, z, r):
    disc(x, z, r * 1.45, E("3C3268"), 0.5, 0, 64)
    disc(x, z, r * 1.2, E("4E4478"), 0.6, 0, 64)
    disc(x, z, r, E("E6DCB4"), 0.8, 0, 64)
    for dx, dz, rr in ((-0.35, 0.3, 0.2), (0.3, -0.15, 0.26), (-0.15, -0.45, 0.12), (0.4, 0.42, 0.1)):
        disc(x + dx * r, z + dz * r, rr * r, E("D2C69E"), 1, 0)


def roofs(seed, base, color, roof, lit, layer):
    rnd = random.Random(seed)
    x = -8.8
    while x < 8.8:
        w, h = rnd.uniform(1.4, 2.4), rnd.uniform(0.7, 1.9)
        rect(x, x + w, base - 1.5, base + h, E(color), layer, 0)
        poly([(x - 0.15, base + h), (x + w + 0.15, base + h), (x + w / 2, base + h + rnd.uniform(0.6, 1.1))],
             E(roof), layer + 0.2, 0)
        for k in range(int(w / 0.7)):
            if rnd.random() < 0.65:
                rrect(x + 0.3 + k * 0.65, x + 0.58 + k * 0.65, base + h - 0.6, base + h - 0.22, 0.07, E(lit),
                      layer + 0.4, 0, 0)
        x += w


def bg_shop_ch3():
    night_sky(31)
    moon(0.0, 6.55, 1.55)
    roofs(5, 3.7, "2C2150", "221A42", "B4905A", 1.2)
    roofs(9, 2.9, "382A5C", "2A1F4A", "C49C60", 1.8)
    floor(("4A3C64", "52436C", "43365C", "5E4C74"), 2.4, 12, planks=False)
    for x0, x1, z, sag in ((-8.6, 0, 9.25, 0.9), (0, 8.6, 9.25, 0.9)):
        bunting(x0, x1, z, sag, ("9C4E6E", "B48A52", "4E828A", "725CA0"), 12)
    for x, z, c, s in ((-6.0, 6.9, "D8875E", 0.95), (-4.3, 7.55, "D8B45E", 0.75), (-2.9, 8.0, "C86C80", 0.6),
                       (2.9, 8.0, "D8B45E", 0.6), (4.3, 7.55, "C86C80", 0.75), (6.0, 6.9, "D8875E", 0.95)):
        lantern(x, z, c, "30265A", 9.8, s)
    # tiang dan tenda gerai festival di sisi
    for sx in (-1, 1):
        rrect(sx * 7.9 - 0.14, sx * 7.9 + 0.14, 2.2, 5.3, 0.06, M("5A3A48"), 4)
        rrect(sx * 5.9 - 0.14, sx * 5.9 + 0.14, 2.2, 5.3, 0.06, M("5A3A48"), 4)
        for k in range(5):
            x = sx * 6.9 - 1.5 + k * 0.6
            c = "8E4466" if k % 2 else "A89678"
            poly([(x, 5.9), (x + 0.6, 5.9), (x + 0.6, 5.15), (x, 5.15)], M(c), 5)
            disc(x + 0.3, 5.15, 0.3, M(c), 5.2, sz=1.0, a0=180, a1=360, n=16)
        rrect(sx * 6.9 - 1.6, sx * 6.9 + 1.6, 3.1, 3.5, 0.08, M("70484A"), 6)
        for k, c in enumerate(("7B9E72", "B8955A", "8A6FA8")):
            jar(sx * 6.9 - 0.8 + k * 0.8, 3.5, c, 0.85, 7)


def bg_title():
    night_sky(77, n=90, zmin=3.8)
    moon(-5.1, 7.3, 0.85)
    roofs(15, 2.6, "2A2050", "201940", "A8884E", 1)
    # pepohonan
    for x, s in ((-7.6, 1.2), (-6.1, 0.85), (6.3, 0.9), (7.7, 1.3)):
        rrect(x - 0.15, x + 0.15, 1.6, 2.8, 0.05, E("2A1E38"), 2.4, 0)
        for dz, w in ((2.2, 1.15), (3.0, 0.92), (3.75, 0.68)):
            poly([(x - w * s, dz), (x + w * s, dz), (x, dz + 1.45 * s)], M("2E5058"), 2.6 + dz * 0.1)
    floor(("483A60", "514168", "403456", "5C4A70"), 2.0, 14, planks=False)
    # cerobong dan asap
    rrect(2.0, 2.75, 5.6, 7.35, 0.06, M("6E4452"), 2.7)
    rrect(1.88, 2.87, 7.3, 7.55, 0.06, M("553442"), 2.8)
    for x, z, r in ((2.45, 7.85, 0.26), (2.75, 8.2, 0.34), (3.2, 8.45, 0.4), (3.8, 8.6, 0.33)):
        disc(x, z, r, E("8880AC"), 2.85 + r * 0.1)
    # rumah toko
    rrect(-3.3, 3.3, 1.9, 5.45, 0.1, M("947C78"), 3)
    for x in (-3.15, -1.2, 1.2, 3.15):
        rrect(x - 0.13, x + 0.13, 1.95, 5.3, 0.04, M("5C3A40"), 3.5)
    rrect(-3.35, 3.35, 4.05, 4.28, 0.05, M("5C3A40"), 3.8)
    poly([(-4.0, 5.2), (4.0, 5.2), (0.0, 8.05)], M("6C4672"), 4, OL, 0.08)
    for row in range(6):
        z = 5.34 + row * 0.38
        half = 4.0 * (8.05 - z - 0.2) / 2.85 - 0.25
        x = -half + (0.2 if row % 2 else 0)
        while x < half - 0.1:
            disc(x + 0.19, z + 0.2, 0.22, M("76507C" if int(x * 3 + row) % 3 else "62406A"), 4.4 + row * 0.02, 0.01,
                 12, 1.0, 180, 360)
            x += 0.42
    disc(0, 6.3, 0.52, M("5C3A40"), 4.8)
    disc(0, 6.3, 0.38, E("E8BC70"), 4.9)
    line([(-0.38, 6.3), (0.38, 6.3)], 0.035, M("5C3A40"), 5)
    line([(0, 5.92), (0, 6.68)], 0.035, M("5C3A40"), 5)
    # pintu dan jendela menyala
    poly(arch(0, 1.95, 4.0, 1.5), M("4E3240"), 4)
    poly(arch(0, 1.95, 3.85, 1.22), M("83574A"), 4.3)
    for x in (-0.3, 0, 0.3):
        line([(x, 2.0), (x, 3.55)], 0.016, M("5C3A40"), 4.6)
    disc(0.35, 2.75, 0.08, M("C8A45E"), 5, 0.012)
    for sx in (-1, 1):
        x = sx * 2.18
        poly(arch(x, 2.55, 3.95, 1.5), M("5C3A40"), 4)
        poly(arch(x, 2.67, 3.82, 1.24), E("E2B066"), 4.3)
        line([(x, 2.7), (x, 3.8)], 0.035, M("5C3A40"), 5)
        line([(x - 0.6, 3.15), (x + 0.6, 3.15)], 0.035, M("5C3A40"), 5)
        for k, c in enumerate(("5C9A78", "A85E72", "6C6FB0")):
            bx = x - 0.4 + k * 0.4
            disc(bx, 2.87, 0.14, M(c), 5.4, 0.012)
            rect(bx - 0.04, bx + 0.04, 2.97, 3.14, M(c), 5.3, 0.01)
        rrect(x - 0.85, x + 0.85, 2.38, 2.58, 0.06, M("70484A"), 6)
        for k in range(8):
            disc(x - 0.7 + k * 0.2, 2.62, 0.12, M("5E8A64" if k % 2 else "4A7258"), 6.3, 0.01, 12)
        lantern(sx * 3.75, 3.95, "E8B864", "41306A", 4.7, 0.65, 7)
        line([(sx * 3.2, 4.7), (sx * 3.78, 4.7)], 0.04, M("3A2834"), 6.5, 0.01)
    # papan nama bergambar botol
    rrect(-0.95, 0.95, 4.18, 5.12, 0.18, M("8A5C46"), 6)
    disc(0, 4.55, 0.3, M("6FAE84"), 7)
    rect(-0.09, 0.09, 4.8, 4.98, M("C8D8D8"), 6.9, 0.012)
    rect(-0.12, 0.12, 4.95, 5.06, M("B08456"), 7.2, 0.012)
    for sx in (-1, 1):
        star4(sx * 0.62, 4.65, 0.16, M("D8B45E"), 7, 0.012)
    plant(-4.35, 1.85, 0.75, "4A6E62", "7A4E56", 0, 7)
    plant(4.35, 1.85, 0.75, "4A6E62", "7A4E56", 0, 7)


def dim(a):
    a[..., :3] = a[..., :3] * 0.9 + np.array((0x1E, 0x14, 0x32), np.float32) / 255 * 0.1
    a[..., 3] = 1
    return a


for fn in (bg_shop_ch1, bg_shop_ch2, bg_shop_ch3, bg_title):
    if wanted(fn.__name__):
        clear()
        random.seed(7)
        fn()
        shoot(fn.__name__, 1680, 960, (-8.4, 8.4, 0.0, 9.6), tilt=0, margin=0.0, post=dim)
print("SELESAI")
