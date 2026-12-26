"""Sprite 10 pelanggan (diam, senang, marah), 256x384.
blender --background --factory-startup --python pelanggan.py -- <folder_hasil> [id ...]
Kepala, wajah, dan tangan memakai fungsi dari petani.py (file itu tidak diubah).
"""
import bpy, math, os, random, sys
import numpy as np
from mathutils import Vector, Matrix

_here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_here, "petani.py"), encoding="utf-8") as _f:
    _src = _f.read().split("\nmoods = [")[0]  # hanya definisi, tanpa render petani
exec(compile(_src, os.path.join(_here, "petani.py"), "exec"), globals())

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT, ONLY = ARGS[0], ARGS[1:]
W, H, SCALE, AIM_Z = 256, 384, 5.2, 2.27
DEF = dict(SKIN=SKIN, HZ=HZ, HA=HA, HB=HB, HC=HC)


def rgb(a, b, c, rim=None):
    return toon(a, b, c, rim)


STEEL = rgb("AEB8D0", "6F749C", "E2E9F8", "FFFFFF")
STEEL_D = rgb("7C85A8", "4E5178", "A9B2CF")
PURPLE = rgb("8A63D2", "55398F", "B595F0")
PURPLE_D = rgb("5E419E", "3B2868", "8463C4")
PALE = rgb("EFC4A4", "B98283", "FFE0C6")
GREY = rgb("C9C6D8", "8D87A8", "EFEDF8")
GOB = rgb("93B848", "56743E", "BEDD6C")
GOB_IN = rgb("C9A06A", "8D6650", "E4C08C")
LEATHER = rgb("8A5A3B", "5B3550", "B77F52")
YELLOW = rgb("FFD84A", "D79B2A", "FFF09A")
PINK = rgb("F2B8C6", "BF7592", "FFDCE4")
ROSE = rgb("D9809C", "9C4C72", "F0A8BC")
PLUM = rgb("7D5A86", "513560", "A47FAC")
TEAL = rgb("4FC4A4", "2C7F80", "8CE8C4", "B8FFE4")
TEAL_D = rgb("31937F", "1F5C66", "4FC4A4")
BELLY = rgb("F6E3A8", "C4A070", "FFF6CC")
MAROON = rgb("A52F48", "681B3C", "D14E62")
NAVY = rgb("3D4A8C", "262B5C", "5B6DBA")
BLACK = rgb("34263F", "211629", "56435F")
SKIN_T = rgb("D9946A", "A4604F", "F0B488")
BEARD = rgb("4A2F2C", "2C1A28", "6E483C")
PARROT = rgb("5BC85A", "2F8456", "96EE7E")
BRONZE = rgb("C98A4E", "85503F", "EDB878", "FFD9A0")
BRONZE_D = rgb("9A6440", "613A3A", "C28858")
RUST = rgb("A4502F", "6E2E30", "C86E3E")
SCREEN = rgb("23454E", "172B38", "33636A")
LED = rgb("7CFFE4", "4FE0C8", "C8FFF4")
LED_R = rgb("FF5A5A", "E0384C", "FF9C8C")
LED_Y = rgb("FFE066", "FFC93C", "FFF3A0")
SPIRIT = rgb("D5EEFF", "8FA9E0", "FFFFFF", "FFFFFF")
SPIRIT_D = rgb("A9CBF2", "7488C4", "D5EEFF")
SILVER = rgb("D3D9EE", "8E93C0", "FFFFFF", "FFFFFF")
HAIR_P = rgb("4B4F9E", "2D2C68", "7379C8")
ICE = rgb("9AD8FF", "5A90D0", "DFF4FF", "FFFFFF")


# ---------------------------------------------------------------- umum
def setg(**kw):
    globals().update(kw)


def lift_parts(before, mat4):
    bpy.context.view_layer.update()
    for o in sc.collection.objects:
        if o not in before:
            o.matrix_world = mat4 @ o.matrix_world


def placed(fn, loc, tilt=0.0, lean=0.0, yaw=0.0):
    """Buat bagian di titik nol, lalu putar dan pindahkan sekaligus."""
    before = set(sc.collection.objects)
    fn()
    lift_parts(before, Matrix.Translation(loc) @ Matrix.Rotation(math.radians(lean), 4, "Y")
               @ Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Rotation(math.radians(yaw), 4, "Z"))


def box(c, size, mat, bevel=0.1, outline=0.028, rot=(0, 0, 0)):
    x, y, z = size[0] / 2, size[1], size[2] / 2
    return prism([(-x, -z), (x, -z), (x, z), (-x, z)], y, c, mat, rot=rot, outline=outline, bevel=bevel)


def torso(mat, wide=1.0, top=1.66, outline=0.032):
    prof = [(0, -1.4), (0.80, -1.4), (0.80, 0.1), (0.77, 0.45), (0.68, 0.95), (0.66, 1.25), (0.50, 1.52), (0.24, top), (0, top)]
    lathe([(r * wide, z) for r, z in prof], (0, 0, 0), mat, outline)


def limb(s, shoulder, elbow, wrist, sleeve, fore, skin, fist=False, puff=1.0, hands=True):
    sh = Vector((s * shoulder[0], shoulder[1], shoulder[2]))
    e = Vector((s * elbow[0], elbow[1], elbow[2]))
    w = Vector((s * wrist[0], wrist[1], wrist[2]))
    ball(sh, (0.23 * puff,) * 3, sleeve, 0.026)
    tube([sh, e], 0.18 * puff, sleeve, 0.026, [1.1, 0.95])
    tube([e, w], 0.125, fore, 0.024, [1.1, 0.85])
    ball(e, (0.19 * puff,) * 3, sleeve, 0.022)
    p = w + (w - e).normalized() * 0.12
    if hands:
        old = SKIN
        setg(SKIN=skin)
        hand(p, s, not fist)
        setg(SKIN=old)
    return p


def vein(x, z, y=-0.9, mat=None):
    for a in range(4):
        t = math.radians(45 + 90 * a)
        c = Vector((x, y, z))
        d, n = Vector((math.cos(t), 0, math.sin(t))), Vector((-math.sin(t), 0, math.cos(t)))
        tube([c + d * 0.09 + n * 0.12, c + d * 0.07, c + d * 0.09 - n * 0.12], 0.038, mat or SCARF, 0.014)


def skull_base(skin, ears=True, blush=BLUSH):
    ball((0, 0, HZ), (HA, HB, HC), skin, 0.032)
    for s in (-1, 1):
        if ears:
            ball((s * (HA - 0.01), 0.02, HZ - 0.08), (0.14, 0.09, 0.19), skin, 0.024)
        if blush:
            on_face(0, s * HA * 0.58, -0.20, (0.14, 0.022, 0.08), blush, -0.005, 0)


def eyes(mood, iris=None, ex=0.30, ez=0.04, k=1.0, white=None, lid=None, skin=None):
    iris = iris or IRIS
    for s in (-1, 1):
        x = s * ex
        if mood == "happy":
            stroke(0, [(x - 0.15 * k, ez - 0.03), (x, ez + 0.11 * k), (x + 0.15 * k, ez - 0.03)], 0.04, DARK, 0.04, [0.5, 1.2, 0.5])
            continue
        h = (0.20 if mood == "idle" else 0.15) * k
        on_face(0, x, ez, (0.165 * k, 0.055, h), white or WHITE, 0.0, 0.016)
        on_face(0, x - s * 0.015, ez - 0.01, (0.105 * k, 0.035, h * 0.68), iris, 0.045, 0.006)
        on_face(0, x - s * 0.02, ez - 0.015, (0.058 * k, 0.02, h * 0.42), DARK, 0.075, 0)
        on_face(0, x - 0.055 * k, ez + h * 0.32, (0.036 * k, 0.012, 0.038 * k), WHITE, 0.095, 0)
        if lid:  # kelopak setengah tertutup
            stroke(0, [(x - 0.18 * k, ez + h * 0.45), (x, ez + h * 0.62), (x + 0.18 * k, ez + h * 0.45)], 0.07 * k, lid, 0.09, [0.7, 1.1, 0.7], 0.012)


def brows(mood, mat, ex=0.30, ez=0.04, r=0.05, worried=False, lift=0.11):
    for s in (-1, 1):
        x = s * ex
        if mood == "angry":
            stroke(0, [(x - s * 0.19, ez + 0.17), (x + s * 0.02, ez + 0.26), (x + s * 0.18, ez + 0.34)], r * 1.1, mat, lift, [1.0, 1.0, 0.6], 0.012)
        elif mood == "idle" and worried:
            stroke(0, [(x - s * 0.16, ez + 0.40), (x, ez + 0.32), (x + s * 0.16, ez + 0.28)], r * 0.85, mat, lift, [1.0, 0.9, 0.6], 0.01)
        else:
            up = 0.05 if mood == "happy" else 0.0
            stroke(0, [(x - 0.15, ez + 0.28 + up), (x, ez + 0.34 + up), (x + 0.15, ez + 0.28 + up)], r * 0.85, mat, lift, [0.6, 1.0, 0.6], 0.01)


def grin(z=-0.43, w=1.0, tongue=True, teeth=True, lift=0.02):
    pts = [(-0.27, 0.11), (0.27, 0.11), (0.23, -0.01), (0.13, -0.11), (0.0, -0.145), (-0.13, -0.11), (-0.23, -0.01)]
    prism([(a * w, b * w) for a, b in pts], 0.06, (0, face_y(0, z, lift), HZ + z), MOUTH, outline=0.018, bevel=0.015)
    if teeth:
        prism([(-0.23 * w, 0.10 * w), (0.23 * w, 0.10 * w), (0.20 * w, 0.045 * w), (-0.20 * w, 0.045 * w)], 0.02,
              (0, face_y(0, z, lift + 0.045), HZ + z), WHITE, outline=0, bevel=0)
    if tongue:
        ball((0.02, face_y(0, z - 0.08, 0.05), HZ + z - 0.09 * w), (0.11 * w, 0.025, 0.045 * w), TONGUE, 0)


def frown(z=-0.42, w=1.0, r=0.048):
    stroke(0, [(-0.22 * w, z - 0.07), (-0.08 * w, z + 0.05), (0.08 * w, z + 0.05), (0.22 * w, z - 0.07)], r, MOUTH, 0.04, [0.6, 1.2, 1.2, 0.6], 0.01)


def open_mouth(z=-0.44, w=0.2, h=0.13):
    on_face(0, 0, z, (w, 0.04, h), MOUTH, 0.01, 0.018)
    on_face(0, 0.01, z - h * 0.45, (w * 0.6, 0.02, h * 0.35), TONGUE, 0.045, 0)


# ---------------------------------------------------------------- petani
def c_farmer(mood):
    farmer(0, mood)
    lathe([(0, -1.4), (0.80, -1.4), (0.813, 0.03), (0, 0.03)], (0, 0, 0), PANTS, 0.026)


# ---------------------------------------------------------------- ksatria
def shield(c, tilt=0):
    def make():
        out = [(-0.50, 0.55), (0.0, 0.66), (0.50, 0.55), (0.46, 0.0), (0.28, -0.38), (0.0, -0.62), (-0.28, -0.38), (-0.46, 0.0)]
        prism(out, 0.14, (0, 0, 0), STEEL, outline=0.03, bevel=0.04)
        prism([(a * 0.77, b * 0.77) for a, b in out], 0.05, (0, -0.08, 0), RED, outline=0.012, bevel=0.02)
        prism([(-0.07, -0.34), (0.07, -0.34), (0.07, 0.36), (-0.07, 0.36)], 0.04, (0, -0.12, 0), GOLD, bevel=0.015)
        prism([(-0.27, 0.05), (0.27, 0.05), (0.27, 0.18), (-0.27, 0.18)], 0.04, (0, -0.125, 0), GOLD, bevel=0.015)
        for x, z in ((-0.42, 0.47), (0.42, 0.47), (0, -0.52)):
            ball((x, -0.09, z), (0.05,) * 3, GOLD, 0.012)
    placed(make, c, lean=tilt)


def c_knight(mood):
    torso(STEEL, 1.02)
    prism([(-0.40, -1.4), (0.40, -1.4), (0.30, 1.30), (-0.30, 1.30)], 0.1, (0, -0.76, 0), RED, outline=0.022, bevel=0.035)
    star((0, -0.86, 0.95), 0.22, GOLD, 0.014)
    torus((0, 0, 0.42), 0.80, 0.075, LEATHER, 0.016)
    box((0, -0.87, 0.42), (0.28, 0.08, 0.24), GOLD, 0.04, 0.016)
    torus((0, 0, 1.62), 0.40, 0.11, STEEL_D, 0.022)
    skull_base(SKIN)
    for x, z, a in ((-0.20, 0.54, 0.35), (0.04, 0.56, -0.2)):  # poni
        stroke(0, [(x, z + 0.08), (x + a * 0.2, z - 0.02), (x + a * 0.45, z - 0.07)], 0.09, HAIR, 0.02, [1.0, 0.8, 0.15], 0.014)
    eyes(mood)
    brows(mood, HAIR, worried=True)
    on_face(0, 0, -0.14, (0.13, 0.12, 0.11), SKIN, 0.02, 0.018)
    if mood == "happy":
        grin()
    elif mood == "idle":  # senyum gugup dan keringat
        stroke(0, [(-0.19, -0.42), (-0.09, -0.37), (0.0, -0.43), (0.09, -0.37), (0.19, -0.42)], 0.03, MOUTH, 0.04)
        ball((0.66, -0.66, HZ + 0.02), (0.09, 0.07, 0.11), ICE, 0.016)
        tube([(0.66, -0.66, HZ + 0.08), (0.66, -0.65, HZ + 0.24)], 0.065, ICE, 0.016, [1.0, 0.05])
    else:
        frown()

    def helm():
        lathe([(0, 0.02), (0.94, 0.02), (0.95, 0.20), (0.86, 0.50), (0.62, 0.74), (0.30, 0.86), (0, 0.89)], (0, 0, 0), STEEL, 0.032)
        torus((0, 0, 0.07), 0.95, 0.075, GOLD, 0.018)
        tube([(0, -0.93, 0.14), (0, -0.77, 0.58), (0, -0.44, 0.83), (0, 0, 0.93), (0, 0.5, 0.8)], 0.065, GOLD, 0.016)
        for a in (-52, -27, 27, 52):
            t = math.radians(a)
            ball((0.965 * math.sin(t), -0.965 * math.cos(t), 0.22), (0.05,) * 3, GOLD, 0.012)
        lathe([(0, 0.80), (0.17, 0.82), (0.13, 1.02), (0, 1.03)], (0, 0, 0), GOLD, 0.02)
        sway = -0.2 if mood == "angry" else 0.0
        for dx, top, end, r, m in ((0.0, 1.62, 1.20, 0.17, RED), (-0.14, 1.42, 0.98, 0.12, SCARF), (0.15, 1.40, 0.90, 0.12, SCARF)):
            tube([(dx * 0.4, 0.0, 0.98), (dx + 0.14, 0.05, top - 0.2 + sway * 0.3), (dx + 0.62 + sway, 0.1, top - 0.25), (dx + 0.92 + sway, 0.1, end - 0.2)],
                 r, m, 0.022, [0.55, 1.25, 1.0, 0.1])
    placed(helm, (0, 0.06, HZ + 0.52), tilt=-12)
    for s in (-1, 1):  # pelindung pipi
        tube([(s * 0.84, -0.20, HZ + 0.55), (s * 0.88, -0.28, HZ + 0.02), (s * 0.70, -0.48, HZ - 0.44)], 0.12, STEEL, 0.022, [1.0, 1.0, 0.45])
        ball((s * 0.93, -0.36, HZ + 0.08), (0.06,) * 3, GOLD, 0.012)

    for s in (-1, 1):
        lathe([(0, 0.20), (0.18, 0.17), (0.31, 0.04), (0.35, -0.10), (0, -0.10)], (s * 0.70, -0.05, 1.36), STEEL, 0.028)
        torus((s * 0.70, -0.05, 1.27), 0.34, 0.045, GOLD, 0.012)
    sh = (0.66, 0.0, 1.30)
    if mood == "idle":
        limb(-1, sh, (0.98, -0.2, 0.80), (0.94, -0.62, 0.90), STEEL_D, STEEL, STEEL, True)
        shield((-0.98, -0.95, 0.90), -8)
        limb(1, sh, (0.98, -0.25, 0.82), (0.66, -0.82, 0.92), STEEL_D, STEEL, STEEL, True)
    elif mood == "happy":
        limb(-1, sh, (0.98, -0.2, 0.80), (0.94, -0.62, 0.90), STEEL_D, STEEL, STEEL, True)
        shield((-0.98, -0.95, 0.88), -10)
        p = limb(1, sh, (1.12, -0.3, 1.30), (1.24, -0.55, 1.92), STEEL_D, STEEL, STEEL, True)
        tube([p + Vector((0, 0, -0.16)), p + Vector((0.03, 0, 0.22))], 0.06, LEATHER, 0.016)
        tube([p + Vector((-0.2, -0.02, 0.22)), p + Vector((0.2, -0.02, 0.22))], 0.055, GOLD, 0.016)
        prism([(-0.11, 0.0), (0.11, 0.0), (0.10, 0.90), (0.0, 1.10), (-0.10, 0.90)], 0.07, p + Vector((0.035, 0, 0.26)), STEEL, outline=0.022, bevel=0.025)
        star(p + Vector((-0.22, -0.1, 1.22)), 0.15, LED_Y)
    else:
        limb(-1, sh, (1.10, -0.3, 1.00), (0.94, -0.80, 1.14), STEEL_D, STEEL, STEEL, True)
        shield((-0.86, -1.12, 1.14), 14)
        limb(1, sh, (1.14, -0.35, 1.05), (0.96, -0.85, 1.42), STEEL_D, STEEL, STEEL, True)
        vein(1.28, HZ + 0.02, -0.7)


# ---------------------------------------------------------------- penyihir tua
def c_witch(mood):
    for s in (-1, 1):  # rambut putih panjang di belakang
        for x, z, x2, z2 in ((0.70, 0.30, 1.14, -0.95), (0.60, 0.20, 0.80, -1.15), (0.78, 0.35, 1.28, -0.45)):
            tube([(s * x, 0.15, HZ + z), (s * (x + 0.28), 0.1, HZ + (z + z2) / 2), (s * x2, 0.0, HZ + z2)],
                 0.19, GREY, 0.026, [1.0, 0.9, 0.12])
    torso(PURPLE)
    torus((0, 0, 0.50), 0.77, 0.07, LEATHER, 0.016)
    star((0, -0.85, 0.50), 0.17, GOLD, 0.014)
    for x, z, r in ((-0.36, 0.95, 0.09), (0.40, 0.16, 0.11), (-0.42, 0.08, 0.08)):
        star((x, -0.80, z), r, LED_Y, 0.008)
    for s in (-1, 1):  # kerah tinggi
        prism([(0.0, 0.0), (s * 0.62, 0.30), (s * 0.50, -0.06), (s * 0.06, -0.42)], 0.08, (s * 0.04, -0.62, 1.55),
              PURPLE_D, rot=(math.radians(-20), 0, 0), bevel=0.03)
    ball((0, -0.66, 1.46), (0.13, 0.09, 0.13), BREW, 0.018)
    torus((0, -0.70, 1.46), 0.13, 0.03, GOLD, 0.01, rot=(math.radians(90), 0, 0))
    skull_base(PALE)
    tube([(0, -0.50, HZ - 0.56), (0, -0.74, HZ - 0.70), (0, -0.90, HZ - 0.72)], 0.19, PALE, 0.022, [1.0, 0.7, 0.3])  # dagu lancip
    eyes(mood, rgb("7BC24A", "3E7A3C", "B8EE7A"), ex=0.31, ez=0.05, lid=PURPLE if mood == "idle" else None)
    brows(mood, GREY, ez=0.05, r=0.058)
    # hidung panjang bengkok, menyamping supaya mulut tetap terlihat
    tube([(0.0, face_y(0, 0.0) + 0.02, HZ - 0.02), (0.20, -0.99, HZ + 0.00), (0.46, -0.98, HZ - 0.06)], 0.105, PALE, 0.022, [0.75, 1.0, 0.55])
    ball((0.46, -0.98, HZ - 0.06), (0.065,) * 3, PALE, 0.016)
    ball((0.34, -1.04, HZ + 0.08), (0.04,) * 3, HAIR, 0.008)
    for s in (-1, 1):
        stroke(0, [(s * 0.55, -0.02), (s * 0.66, -0.05)], 0.012, MOUTH, 0.03)
    if mood == "happy":
        grin(-0.45, 1.05)
    elif mood == "idle":  # senyum jahil miring
        stroke(0, [(-0.26, -0.46), (-0.08, -0.52), (0.14, -0.47), (0.30, -0.33)], 0.035, MOUTH, 0.045, [0.6, 1.1, 1.1, 0.5])
        prism([(-0.05, 0.0), (0.05, 0.0), (0.0, -0.09)], 0.02, (-0.10, face_y(-0.1, -0.52, 0.09), HZ - 0.51), WHITE, outline=0.01, bevel=0)
    else:
        open_mouth(-0.50, 0.21, 0.13)
        vein(-1.10, HZ + 0.05, -0.7)

    def hat_():
        lathe([(0, 0.02), (1.05, -0.02), (1.38, 0.0), (1.37, 0.09), (1.0, 0.11), (0.7, 0.13), (0, 0.13)], (0, 0, 0), PURPLE_D, 0.03)
        lathe([(0.86, 0.08), (0.70, 0.42), (0.52, 0.72), (0, 0.72)], (0, 0, 0), PURPLE, 0.03)
        bend = 1.35 if mood == "angry" else 0.9
        tube([(0, 0, 0.62), (0.02, 0, 1.12), (0.30, 0, 1.42), (bend, 0, 1.34 if mood != "happy" else 1.6)], 0.50, PURPLE, 0.03, [1.0, 0.62, 0.36, 0.06])
        lathe([(0.855, 0.12), (0.80, 0.27), (0.75, 0.36), (0.72, 0.35)], (0, 0, 0), BLACK, 0.012)
        box((0, -0.86, 0.23), (0.34, 0.08, 0.30), GOLD, 0.04, 0.016, rot=(math.radians(-18), 0, 0))
        box((0, -0.91, 0.23), (0.17, 0.04, 0.14), PURPLE, 0.02, 0.008, rot=(math.radians(-18), 0, 0))
        star((-0.30, -0.66, 0.66), 0.14, LED_Y, 0.01)
    placed(hat_, (0, 0.10, HZ + 0.55), tilt=-18, lean=-5)

    def staff(x, y, z, lean):
        def make():
            tube([(0, 0, -1.5), (0.05, 0, -0.5), (-0.04, 0, 0.4), (0.02, 0, 0.9)], 0.07, WOOD, 0.02)
            tube([(0.02, 0, 0.86), (-0.22, 0, 1.06), (-0.17, 0, 1.36), (0.0, 0, 1.42)], 0.055, WOOD, 0.018, [1.2, 1.0, 0.8, 0.3])
            tube([(0.02, 0, 0.86), (0.24, 0, 1.04), (0.23, 0, 1.28)], 0.055, WOOD, 0.018, [1.2, 1.0, 0.3])
            ball((0.02, 0, 1.16), (0.17,) * 3, LED if mood != "angry" else LED_R, 0.022)
            ball((-0.04, -0.15, 1.22), (0.045,) * 3, WHITE, 0)
        placed(make, (x, y, z), lean=lean)

    sh = (0.58, 0.02, 1.34)
    if mood == "idle":
        p = limb(1, sh, (1.02, -0.1, 0.85), (1.08, -0.60, 0.98), PURPLE, PURPLE_D, PALE, True)
        staff(p.x, p.y + 0.06, p.z + 0.1, 5)
        limb(-1, sh, (0.98, -0.25, 0.80), (0.48, -0.86, 0.90), PURPLE, PURPLE_D, PALE)
    elif mood == "happy":
        p = limb(1, sh, (1.06, -0.2, 1.00), (1.12, -0.60, 1.34), PURPLE, PURPLE_D, PALE, True)
        staff(p.x, p.y + 0.06, p.z + 0.1, 8)
        limb(-1, sh, (1.06, -0.3, 1.05), (1.20, -0.55, 1.65), PURPLE, PURPLE_D, PALE)
        for x, z, r in ((0.62, 1.55, 0.13), (1.45, 1.05, 0.10), (-1.45, 2.35, 0.12)):
            star((x, -0.9, z), r, LED_Y)
    else:
        p = limb(1, sh, (1.12, -0.3, 1.05), (1.02, -0.78, 1.28), PURPLE, PURPLE_D, PALE, True)
        staff(p.x, p.y + 0.06, p.z + 0.1, 16)
        limb(-1, sh, (1.14, -0.35, 1.05), (0.98, -0.85, 1.40), PURPLE, PURPLE_D, PALE, True)


# ---------------------------------------------------------------- goblin
def watch(c):
    ball(c, (0.30, 0.10, 0.30), GOLD, 0.024)
    ball(c + Vector((0, -0.08, 0)), (0.23, 0.04, 0.23), CREAM, 0.012)
    for k in range(12):
        a = k * math.pi / 6
        ball(c + Vector((0.18 * math.sin(a), -0.125, 0.18 * math.cos(a))), (0.016,) * 3, DARK, 0)
    tube([c + Vector((0, -0.14, 0)), c + Vector((0, -0.14, 0.17))], 0.018, DARK, 0)
    tube([c + Vector((0, -0.14, 0)), c + Vector((0.12, -0.14, -0.04))], 0.022, RED, 0)
    torus(c + Vector((0, 0, 0.36)), 0.08, 0.03, GOLD, 0.012, rot=(math.radians(90), 0, 0))


def c_goblin(mood):
    setg(HZ=2.02, HA=0.80, HB=0.70, HC=0.70)
    torso(GOB, 0.82, 1.45)
    for s in (-1, 1):  # rompi
        prism([(s * 0.10, -1.4), (s * 0.66, -1.4), (s * 0.55, 0.9), (s * 0.34, 1.28), (s * 0.28, 0.6)], 0.12, (0, -0.62, 0), LEATHER, outline=0.024, bevel=0.04)
        for z in (0.2, 0.55):
            ball((s * 0.26, -0.72, z), (0.06, 0.04, 0.06), GOLD, 0.012)
    torus((0, 0, 0.10), 0.66, 0.08, BLACK, 0.016)
    lathe([(0, -0.22), (0.20, -0.18), (0.24, 0.02), (0.14, 0.14), (0.17, 0.20), (0, 0.18)], (0.46, -0.72, 0.02), CORK, 0.022)

    # telinga sangat panjang
    droop = {"idle": 0.34, "happy": 0.62, "angry": 0.10}[mood]
    for s in (-1, 1):
        tube([(s * 0.66, 0.05, HZ - 0.02), (s * 1.10, 0.05, HZ + droop * 0.45), (s * 1.56, 0.05, HZ + droop)],
             0.22, GOB, 0.028, [1.0, 0.85, 0.05])
        tube([(s * 0.80, -0.14, HZ + 0.02), (s * 1.10, -0.13, HZ + droop * 0.48), (s * 1.34, -0.07, HZ + droop * 0.75)],
             0.10, GOB_IN, 0, [1.0, 0.8, 0.05])
    torus((-1.02, -0.02, HZ + droop * 0.4 - 0.22), 0.11, 0.028, GOLD, 0.012, rot=(math.radians(90), 0, 0))
    skull_base(GOB, ears=False, blush=None)
    for x, x2, z2 in ((-0.12, -0.42, 1.05), (0.02, 0.06, 1.16), (0.14, 0.44, 0.98)):  # jambul
        tube([(x, -0.2, HZ + 0.6), ((x + x2) / 2, -0.25, HZ + 0.92), (x2, -0.2, HZ + z2)], 0.10, BEARD, 0.022, [1.0, 0.7, 0.05])
    eyes(mood, rgb("FFB02E", "D0701E", "FFD870"), ex=0.29, ez=0.07, k=1.05, white=rgb("FFF2A8", "D9BE70", "FFFBD8"))
    brows(mood, TEAL_D if False else rgb("567234", "354826", "6E8E44"), ez=0.07, r=0.06, worried=True)
    tube([(0, face_y(0, -0.08) + 0.04, HZ - 0.08), (0, -0.88, HZ - 0.18), (0, -0.96, HZ - 0.24)], 0.11, GOB, 0.022, [0.7, 1.0, 0.45])
    z = -0.38
    if mood == "happy":
        grin(-0.40, 1.15, teeth=False)
    elif mood == "idle":
        open_mouth(-0.42, 0.20, 0.09)
        z = -0.37
    else:
        open_mouth(-0.44, 0.25, 0.15)
        z = -0.33
    prism([(-0.065, 0.04), (0.065, 0.04), (0.05, -0.10), (-0.05, -0.10)], 0.04, (0.09, face_y(0.09, z, 0.10), HZ + z), CREAM, outline=0.014, bevel=0.02)

    sh = (0.48, 0.0, 1.18)
    if mood == "idle":
        limb(-1, sh, (0.90, -0.2, 0.62), (0.80, -0.75, 0.80), GOB, GOB, GOB, True, 0.75)
        watch(Vector((-0.80, -1.0, 0.82)))
        limb(1, sh, (0.95, -0.25, 0.70), (1.08, -0.60, 1.10), GOB, GOB, GOB, False, 0.75)
        for x, z2 in ((1.34, 1.95), (1.44, 1.72)):  # garis buru-buru
            tube([(x, -0.6, z2), (x + 0.22, -0.6, z2 + 0.04)], 0.028, WHITE, 0.016, [0.3, 1.0])
    elif mood == "happy":
        limb(-1, sh, (1.00, -0.3, 0.95), (1.20, -0.55, 1.45), GOB, GOB, GOB, False, 0.75)
        limb(1, sh, (1.00, -0.3, 0.95), (1.20, -0.55, 1.45), GOB, GOB, GOB, False, 0.75)
        ball((0, -0.86, 0.66), (0.13, 0.06, 0.13), GOLD, 0.018)
    else:
        limb(-1, sh, (1.02, -0.3, 0.80), (0.92, -0.85, 1.00), GOB, GOB, GOB, True, 0.75)
        watch(Vector((-0.92, -1.08, 1.05)))
        limb(1, sh, (1.08, -0.35, 1.00), (1.05, -0.80, 1.62), GOB, GOB, GOB, True, 0.75)
        vein(0.95, HZ + 0.85, -0.6)


# ---------------------------------------------------------------- nenek herbalis
def herbs(c):
    for dx, dz, m in ((-0.30, 0.52, GREEN), (-0.08, 0.66, LEAF_D), (0.16, 0.62, GREEN), (0.34, 0.44, LEAF_D)):
        tube([c + Vector((0, 0, -0.2)), c + Vector((dx * 0.5, -0.02, dz * 0.6)), c + Vector((dx, -0.03, dz))], 0.028, LEAF_D, 0.01)
        ball(c + Vector((dx, -0.04, dz)), (0.12, 0.06, 0.18), m, 0.018, rot=(0, math.atan2(dx, dz), 0))
    for dx, dz in ((-0.20, 0.66), (0.06, 0.82), (0.30, 0.64)):
        for k in range(5):
            a = k * 2 * math.pi / 5
            ball(c + Vector((dx + 0.065 * math.cos(a), -0.08, dz + 0.065 * math.sin(a))), (0.055, 0.03, 0.055), CREAM, 0.009)
        ball(c + Vector((dx, -0.12, dz)), (0.04,) * 3, LED_Y, 0)


def c_granny(mood):
    ball((0, 0.30, HZ + 0.86), (0.44, 0.40, 0.38), GREY, 0.03)  # sanggul
    torus((0, 0.26, HZ + 0.66), 0.36, 0.06, ROSE, 0.016)
    tube([(-0.66, 0.2, HZ + 1.14), (0.66, 0.2, HZ + 0.74)], 0.035, WOOD, 0.014)
    ball((-0.70, 0.2, HZ + 1.16), (0.11,) * 3, ROSE, 0.018)
    torso(PLUM)
    # syal rajut
    lathe([(0.80, 0.55), (0.76, 0.95), (0.72, 1.30), (0.56, 1.60), (0.26, 1.72), (0, 1.72)], (0, 0.03, 0), PINK, 0.03)
    prism([(-0.36, 1.66), (0.36, 1.66), (0.0, 0.98)], 0.08, (0, -0.70, 0), PLUM, outline=0.018, bevel=0.02)
    prism([(-0.13, 1.64), (0.13, 1.64), (0.0, 1.40)], 0.05, (0, -0.76, 0), CREAM, outline=0.012, bevel=0.015)
    for s in (-1, 1):
        tube([(s * 0.46, -0.52, 1.66), (s * 0.30, -0.78, 1.30), (0.0, -0.85, 0.98)], 0.11, PINK, 0.024, [0.9, 1.1, 0.9])
        tube([(s * 0.04, -0.86, 0.94), (s * 0.20, -0.90, 0.60), (s * 0.34, -0.88, 0.34)], 0.12, PINK, 0.024, [0.8, 1.0, 0.75])
        for k in (-1, 0, 1):
            tube([(s * 0.34 + k * 0.07, -0.90, 0.32), (s * 0.36 + k * 0.11, -0.90, 0.10)], 0.028, ROSE, 0.01)
        for k in range(9):  # tepi rajut
            a = math.radians(-64 + k * 16)
            ball((0.775 * math.sin(a), 0.03 - 0.775 * math.cos(a), 0.60), (0.07, 0.04, 0.07), ROSE, 0.01)
    ball((0, -0.95, 0.97), (0.14, 0.07, 0.14), GOLD, 0.018)
    ball((0, -1.02, 0.97), (0.075, 0.04, 0.075), RED, 0.01)
    skull_base(PALE)
    for s in (-1, 1):
        for x, z, r in ((0.80, 0.14, 0.20), (0.70, 0.40, 0.25), (0.46, 0.58, 0.27), (0.16, 0.66, 0.27)):
            ball((s * x, -0.16 - (0.8 - x) * 0.34, HZ + z), (r, r, r * 0.9), GREY, 0.022)
        ball((s * 0.90, -0.10, HZ - 0.28), (0.07,) * 3, GOLD, 0.014)
    eyes(mood, ex=0.31, ez=0.02, k=0.9)
    brows(mood, GREY, ex=0.31, ez=0.05, r=0.048, lift=0.14)
    on_face(0, 0, -0.17, (0.12, 0.11, 0.10), PALE, 0.02, 0.018)
    for s in (-1, 1):  # kacamata bulat
        y = face_y(s * 0.31, 0.0, 0.17)
        torus((s * 0.31, y, HZ + 0.0), 0.245, 0.028, GOLD, 0.012, rot=(math.radians(90), 0, 0))
        tube([(s * 0.55, y, HZ + 0.02), (s * 0.87, -0.12, HZ + 0.02)], 0.022, GOLD, 0.009)
        stroke(0, [(s * 0.56, -0.20), (s * 0.66, -0.17)], 0.011, MOUTH, 0.02)
    tube([(-0.07, face_y(0, 0, 0.18), HZ + 0.04), (0, face_y(0, 0, 0.22), HZ + 0.09), (0.07, face_y(0, 0, 0.18), HZ + 0.04)], 0.022, GOLD, 0.009)
    if mood == "happy":
        grin(-0.43, 0.85, teeth=False)
    elif mood == "idle":
        stroke(0, [(-0.18, -0.39), (0.0, -0.46), (0.18, -0.39)], 0.033, MOUTH, 0.04, [0.6, 1.1, 0.6])
    else:
        frown(-0.43, 0.85, 0.04)
        vein(1.15, HZ + 0.50, -0.5)

    sh = (0.66, 0.0, 1.25)
    if mood == "idle":
        p = limb(-1, sh, (1.02, -0.2, 0.75), (0.86, -0.78, 0.82), PINK, PLUM, PALE, True)
        herbs(p + Vector((-0.04, -0.12, 0.05)))
        limb(1, sh, (1.02, -0.3, 0.72), (0.52, -0.92, 0.62), PINK, PLUM, PALE)
    elif mood == "happy":
        limb(-1, sh, (1.02, -0.3, 0.80), (0.46, -0.88, 1.22), PINK, PLUM, PALE, True)
        limb(1, sh, (1.02, -0.3, 0.80), (0.46, -0.88, 1.22), PINK, PLUM, PALE, True)
        for x, z, r in ((-1.25, 2.1, 0.15), (1.28, 1.9, 0.12)):
            heart((x, -0.8, z), r)
    else:
        p = limb(-1, sh, (1.06, -0.2, 0.75), (1.00, -0.72, 0.80), PINK, PLUM, PALE, True)
        herbs(p + Vector((-0.06, -0.12, 0.05)))
        limb(1, sh, (1.14, -0.3, 1.00), (1.16, -0.70, 1.62), PINK, PLUM, PALE)


def heart(c, r):
    pts = []
    for i in range(24):
        t = i * 2 * math.pi / 24
        pts.append((r * math.sin(t) ** 3, r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16))
    prism(pts, 0.06, c, RED, outline=0.016, bevel=0.015)


# ---------------------------------------------------------------- naga kecil
def c_dragon(mood):
    setg(HZ=2.28, HA=0.82, HB=0.72, HC=0.74)
    # sayap mungil
    up = {"idle": 0.0, "happy": 0.32, "angry": 0.18}[mood]
    for s in (-1, 1):
        pts = [(0.35, 0.95), (0.90, 1.95 + up), (1.60, 1.90 + up * 1.4), (1.42, 1.52 + up), (1.58, 1.14 + up * 0.7), (1.14, 1.12), (1.10, 0.68)]
        prism([(s * a, b) for a, b in pts], 0.10, (0, 0.45, 0), TEAL_D, outline=0.03, bevel=0.03)
        for end in ((1.58, 1.88 + up * 1.4), (1.54, 1.16 + up * 0.7)):
            tube([(s * 0.5, 0.36, 1.1), (s * 0.95, 0.36, 1.90 + up), (s * end[0], 0.36, end[1])], 0.055, TEAL, 0.018, [1.0, 1.0, 0.25])
    torso(TEAL, 0.98)
    lathe([(0, -1.4), (0.52, -1.4), (0.54, 0.4), (0.44, 1.0), (0.24, 1.42), (0, 1.5)], (0, -0.36, 0), BELLY, 0.022)
    for z, r in ((-0.05, 0.54), (0.30, 0.54), (0.65, 0.49), (1.00, 0.44)):
        tube([(-r * 0.85, -0.36 - r * 0.62, z + 0.07), (0, -0.37 - r * 1.02, z - 0.04), (r * 0.85, -0.36 - r * 0.62, z + 0.07)], 0.022, CORK, 0)
    # tanduk, sirip telinga, duri
    for s in (-1, 1):
        tube([(s * 0.40, 0.05, HZ + 0.55), (s * 0.66, 0.12, HZ + 1.05), (s * 0.60, 0.2, HZ + 1.42)], 0.17, BELLY, 0.028, [1.0, 0.7, 0.05])
        for k in (0.35, 0.62):
            torus((s * (0.40 + k * 0.5), 0.05 + k * 0.13, HZ + 0.55 + k * 0.85), 0.15 - k * 0.09, 0.025, CORK, 0.008, rot=(0, s * math.radians(26), 0))
        prism([(s * 0.66, 0.22), (s * 1.34, 0.46), (s * 1.12, 0.14), (s * 1.30, -0.10), (s * 0.66, -0.26)], 0.10, (0, 0.02, HZ), TEAL_D, outline=0.028, bevel=0.03)
    for x, z, r in ((0.0, 0.70, 0.17), (0.0, 0.93, 0.13)):
        tube([(x, -0.05, HZ + z - 0.05), (x, 0.05, HZ + z + r * 1.4)], r, RED, 0.022, [1.0, 0.05])
    skull_base(TEAL, ears=False, blush=None)
    for x, z in ((-0.62, 0.34), (-0.70, 0.16), (0.66, 0.30)):
        on_face(0, x, z, (0.07, 0.02, 0.06), TEAL_D, 0.0, 0)
    eyes(mood, rgb("FFB02E", "D0701E", "FFD870"), ex=0.32, ez=0.18, k=1.08, lid=TEAL if mood == "idle" else None)
    brows(mood, TEAL_D, ex=0.32, ez=0.18, r=0.065, lift=0.12, worried=True)
    # moncong
    mz = HZ - 0.27
    ball((0, -0.74, mz), (0.56, 0.50, 0.32), TEAL, 0.03)
    for s in (-1, 1):
        ball((s * 0.20, -1.14, mz + 0.18), (0.12, 0.11, 0.10), TEAL, 0.018)
        ball((s * 0.20, -1.25, mz + 0.18), (0.055, 0.02, 0.04), DARK, 0)
        ball((s * 0.52, -1.0, mz + 0.02), (0.13, 0.03, 0.08), BLUSH if mood != "angry" else RED, 0)

    def fang(x, y, z, d=-0.13):
        prism([(-0.055, 0.0), (0.055, 0.0), (0.0, d)], 0.04, (x, y, z), WHITE, outline=0.012, bevel=0.008)

    if mood == "idle":
        tube([(-0.30, -1.16, mz - 0.07), (0.0, -1.26, mz - 0.13), (0.30, -1.16, mz - 0.07)], 0.032, DARK, 0, [0.6, 1.1, 0.6])
        fang(0.22, -1.24, mz - 0.10)
        # hidung meler karena pilek
        tube([(-0.21, -1.27, mz + 0.14), (-0.23, -1.29, mz + 0.0)], 0.035, ICE, 0.012, [0.5, 1.0])
        ball((-0.23, -1.29, mz - 0.03), (0.07, 0.06, 0.09), ICE, 0.014)
    elif mood == "happy":
        pts = [(-0.34, 0.07), (0.34, 0.07), (0.24, -0.11), (0.0, -0.19), (-0.24, -0.11)]
        prism(pts, 0.08, (0, -1.21, mz - 0.07), MOUTH, outline=0.02, bevel=0.02)
        ball((0, -1.25, mz - 0.19), (0.15, 0.03, 0.055), TONGUE, 0)
        for x in (-0.23, 0.23):
            fang(x, -1.27, mz - 0.01, -0.11)
        for x, z, r in ((-1.2, 1.55, 0.15), (1.25, 2.9, 0.13)):
            star((x, -0.8, z), r, LED_Y)
    else:
        pts = [(-0.34, 0.04), (-0.17, 0.10), (0.17, 0.10), (0.34, 0.04), (0.24, -0.17), (-0.24, -0.17)]
        prism(pts, 0.08, (0, -1.21, mz - 0.09), MOUTH, outline=0.02, bevel=0.02)
        for x in (-0.22, -0.08, 0.08, 0.22):
            fang(x, -1.27, mz - 0.0, -0.09)
        for s in (-1, 1):  # api dari hidung
            for m, r, k in ((FIRE_O, 0.17, 1.0), (FIRE_Y, 0.09, 0.72)):
                y = -1.30 - (1 - k) * 0.4
                tube([(s * 0.22, y, mz + 0.18), (s * (0.22 + 0.45 * k), y, mz + 0.14), (s * (0.22 + 0.95 * k), y, mz + 0.34 * k)],
                     r, m, 0.02 if m == FIRE_O else 0, [0.3, 1.2, 0.05])
        vein(1.05, HZ + 0.95, -0.5)

    sh = (0.62, 0.0, 1.22)
    if mood == "idle":
        limb(-1, sh, (0.98, -0.25, 0.75), (0.56, -0.86, 0.62), TEAL, TEAL, TEAL, False, 0.9)
        limb(1, sh, (0.98, -0.25, 0.75), (0.56, -0.86, 0.62), TEAL, TEAL, TEAL, False, 0.9)
    elif mood == "happy":
        limb(-1, sh, (1.06, -0.3, 0.95), (1.22, -0.60, 1.38), TEAL, TEAL, TEAL, False, 0.9)
        limb(1, sh, (1.06, -0.3, 0.95), (1.22, -0.60, 1.38), TEAL, TEAL, TEAL, False, 0.9)
    else:
        limb(-1, sh, (1.10, -0.35, 0.80), (0.92, -0.85, 1.00), TEAL, TEAL, TEAL, True, 0.9)
        limb(1, sh, (1.10, -0.35, 0.80), (0.92, -0.85, 1.00), TEAL, TEAL, TEAL, True, 0.9)


# ---------------------------------------------------------------- bajak laut
def parrot(c, mood):
    for k, m in enumerate((RED, ICE, YELLOW)):
        tube([c + Vector((-0.02 * k, 0.05, -0.15)), c + Vector((-0.14 - 0.07 * k, 0.08, -0.72 + 0.06 * k))], 0.07, m, 0.018, [1.0, 0.2])
    ball(c, (0.27, 0.25, 0.36), PARROT, 0.028)
    h = c + Vector((0.02, -0.05, 0.42))
    ball(h, (0.24, 0.22, 0.22), RED, 0.026)
    for s in (-1, 1):
        ball(h + Vector((s * 0.10, -0.19, 0.04)), (0.075, 0.03, 0.075), CREAM, 0.01)
        if mood == "happy":
            tube([h + Vector((s * 0.10 - 0.05, -0.24, 0.02)), h + Vector((s * 0.10, -0.24, 0.08)), h + Vector((s * 0.10 + 0.05, -0.24, 0.02))], 0.016, DARK, 0)
        else:
            ball(h + Vector((s * 0.09, -0.23, 0.04)), (0.035, 0.02, 0.04), DARK, 0)
    tube([h + Vector((0, -0.19, -0.01)), h + Vector((0, -0.34, -0.03)), h + Vector((0, -0.34, -0.17))], 0.085, YELLOW, 0.018, [1.0, 0.8, 0.1])
    for s in (-1, 1):
        if mood == "angry":  # sayap terkembang
            tube([c + Vector((s * 0.2, 0, 0.1)), c + Vector((s * 0.42, 0, 0.36)), c + Vector((s * 0.5, 0, 0.62))], 0.13, PARROT, 0.022, [1.0, 0.9, 0.15])
        else:
            tube([c + Vector((s * 0.22, -0.05, 0.14)), c + Vector((s * 0.26, -0.1, -0.08)), c + Vector((s * 0.14, -0.08, -0.34))], 0.11, TEAL_D, 0.018, [1.0, 0.9, 0.2])
    for s in (-1, 1):
        tube([c + Vector((s * 0.09, -0.16, -0.31)), c + Vector((s * 0.11, -0.22, -0.42))], 0.035, CORK, 0.01)


def c_pirate(mood):
    torso(MAROON, 1.03)
    prism([(-0.22, -1.4), (0.22, -1.4), (0.30, 1.45), (-0.30, 1.45)], 0.1, (0, -0.75, 0), CREAM, outline=0.02, bevel=0.035)
    for s in (-1, 1):  # kerah mantel
        prism([(s * 0.20, 0.55), (s * 0.34, 1.55), (s * 0.66, 1.42), (s * 0.54, 1.10)], 0.09, (0, -0.79, 0), BLACK, outline=0.022, bevel=0.03)
        tube([(s * 0.27, -0.85, -1.4), (s * 0.25, -0.85, 0.55), (s * 0.38, -0.84, 1.45)], 0.035, GOLD, 0.01)
        for z in (0.38, 0.72):
            ball((s * 0.42, -0.74 + (z - 0.38) * 0.05, z), (0.075, 0.05, 0.075), GOLD, 0.014)
    torus((0, 0, 0.10), 0.81, 0.09, BLACK, 0.016)
    box((0, -0.91, 0.10), (0.34, 0.08, 0.28), GOLD, 0.05, 0.018)
    skull_base(SKIN_T)
    for s in (-1, 1):
        for x, z, r in ((0.80, 0.34, 0.20), (0.82, 0.12, 0.17)):
            ball((s * x, -0.10, HZ + z), (r, r, r), BEARD, 0.022)
    # janggut
    for x, z, r in ((-0.62, -0.34, 0.19), (-0.47, -0.53, 0.23), (-0.23, -0.66, 0.26), (0.02, -0.72, 0.28),
                    (0.27, -0.66, 0.26), (0.50, -0.52, 0.23), (0.64, -0.33, 0.19)):
        ball((x, face_y(x * 0.9, max(z, -0.6)) - 0.02, HZ + z), (r, r * 0.8, r), BEARD, 0.022)
    eyes(mood, ex=0.30, ez=0.06)
    brows(mood, BEARD, ez=0.06, r=0.065, lift=0.13)
    on_face(0, 0, -0.14, (0.15, 0.13, 0.12), SKIN_T, 0.03, 0.02)
    # penutup mata
    on_face(0, 0.31, 0.05, (0.215, 0.06, 0.19), BLACK, 0.12, 0.022)
    on_face(0, 0.31, 0.04, (0.06, 0.02, 0.06), GOLD, 0.19, 0)
    stroke(0, [(-0.62, 0.48), (-0.12, 0.32), (0.31, 0.10), (0.62, 0.03), (0.82, -0.02)], 0.028, BLACK, 0.11)
    for s in (-1, 1):  # kumis
        tube([(s * 0.02, -0.92, HZ - 0.26), (s * 0.24, -0.90, HZ - 0.30), (s * 0.48, -0.74, HZ - (0.14 if mood == "happy" else 0.36))],
             0.085, BEARD, 0.018, [1.0, 0.9, 0.1])
    y = face_y(0, -0.46, 0.22)
    if mood == "happy":
        prism([(-0.22, 0.06), (0.22, 0.06), (0.14, -0.11), (-0.14, -0.11)], 0.06, (0, y, HZ - 0.43), MOUTH, outline=0.018, bevel=0.02)
        prism([(-0.19, 0.055), (0.19, 0.055), (0.17, 0.0), (-0.17, 0.0)], 0.02, (0, y - 0.045, HZ - 0.43), WHITE, outline=0, bevel=0)
        prism([(0.04, 0.055), (0.11, 0.055), (0.105, 0.0), (0.045, 0.0)], 0.02, (0, y - 0.06, HZ - 0.43), GOLD, outline=0, bevel=0)
    elif mood == "idle":
        tube([(-0.16, y, HZ - 0.42), (0.0, y - 0.03, HZ - 0.47), (0.18, y, HZ - 0.40)], 0.036, MOUTH, 0.01, [0.6, 1.1, 0.6])
    else:
        ball((0, y + 0.01, HZ - 0.47), (0.19, 0.05, 0.13), MOUTH, 0.018)
        prism([(-0.13, 0.03), (0.13, 0.03), (0.12, -0.02), (-0.12, -0.02)], 0.02, (0, y - 0.05, HZ - 0.39), WHITE, outline=0, bevel=0)
        vein(1.10, HZ - 0.02, -0.75)
    torus((0.93, -0.05, HZ - 0.34), 0.13, 0.032, GOLD, 0.012, rot=(math.radians(90), 0, 0))

    def hat_():
        lathe([(0.86, 0.0), (0.80, 0.34), (0.60, 0.60), (0.30, 0.72), (0, 0.74)], (0, 0, 0), BLACK, 0.03)
        lathe([(0, 0.0), (0.92, 0.0), (0.92, 0.07), (0, 0.07)], (0, 0, 0), BLACK, 0.028)
        front = [(-1.38, 0.34), (-1.02, 0.02), (0, -0.04), (1.02, 0.02), (1.38, 0.34), (0.82, 0.34), (0.45, 0.62), (0, 0.72), (-0.45, 0.62), (-0.82, 0.34)]
        prism(front, 0.16, (0, -0.80, 0), MAROON, rot=(math.radians(-8), 0, 0), outline=0.03, bevel=0.05)
        top = front[4:] + front[:1]
        tube([(a, -0.90, b) for a, b in reversed(top)], 0.045, GOLD, 0.012)
        ball((0, -0.93, 0.34), (0.17, 0.07, 0.15), CREAM, 0.016)
        box((0, -0.93, 0.19), (0.17, 0.07, 0.11), CREAM, 0.025, 0.012)
        for s in (-1, 1):
            ball((s * 0.065, -1.0, 0.33), (0.04, 0.02, 0.048), DARK, 0)
            tube([(-s * 0.26, -0.91, 0.08), (s * 0.26, -0.91, 0.30)], 0.028, CREAM, 0.01)
    placed(hat_, (0, 0.08, HZ + 0.52), tilt=-12, lean=4)

    sh = (0.66, 0.0, 1.28)
    if mood == "idle":
        limb(-1, sh, (1.02, -0.2, 0.75), (0.95, -0.65, 0.55), MAROON, MAROON, SKIN_T, True)
        limb(1, sh, (1.06, -0.3, 0.75), (0.74, -0.85, 0.62), MAROON, MAROON, SKIN_T, True)
        parrot(Vector((-1.12, -0.35, 1.78)), mood)
    elif mood == "happy":
        limb(-1, sh, (1.02, -0.2, 0.75), (0.95, -0.65, 0.55), MAROON, MAROON, SKIN_T, True)
        parrot(Vector((-1.12, -0.35, 1.82)), mood)
        p = limb(1, sh, (1.08, -0.3, 0.95), (1.14, -0.62, 1.45), MAROON, MAROON, SKIN_T)
        for dx, dz in ((0.02, 0.62), (0.20, 0.92), (-0.14, 1.12)):
            ball(p + Vector((dx, -0.1, dz)), (0.17, 0.05, 0.17), GOLD, 0.018)
            torus(p + Vector((dx, -0.16, dz)), 0.09, 0.018, LED_Y, 0, rot=(math.radians(90), 0, 0))
    else:
        limb(-1, sh, (1.05, -0.25, 0.75), (0.98, -0.75, 0.75), MAROON, MAROON, SKIN_T, True)
        parrot(Vector((-1.10, -0.35, 1.80)), mood)
        limb(1, sh, (1.14, -0.35, 1.05), (1.00, -0.85, 1.42), MAROON, MAROON, SKIN_T, True)
    torus((-0.76, -0.12, 1.42), 0.22, 0.09, GOLD, 0.018)
    torus((0.76, -0.12, 1.42), 0.22, 0.09, GOLD, 0.018)


# ---------------------------------------------------------------- robot tua
def bolt(x, y, z, r=0.07):
    ball((x, y, z), (r, r * 0.6, r), STEEL, 0.014)
    tube([(x - r * 0.6, y - r * 0.6, z), (x + r * 0.6, y - r * 0.6, z)], r * 0.16, DARK, 0)


def claw(p, s, spread):
    ball(p, (0.15, 0.14, 0.15), STEEL_D, 0.022)
    for d in (-1, 1):
        tube([p + Vector((d * 0.07, -0.05, 0.06)), p + Vector((d * (0.20 + spread), -0.08, 0.20)), p + Vector((d * 0.07, -0.08, 0.38))],
             0.065, STEEL, 0.02, [1.0, 1.0, 0.45])


def r_arm(s, elbow, wrist, spread=0.03):
    sh = Vector((s * 0.82, 0.0, 1.20))
    e, w = Vector((s * elbow[0], elbow[1], elbow[2])), Vector((s * wrist[0], wrist[1], wrist[2]))
    ball(sh, (0.23, 0.23, 0.23), BRONZE_D, 0.026)
    for a, b in ((sh, e), (e, w)):
        tube([a, b], 0.09, STEEL_D, 0.022)
        for t in (0.35, 0.55, 0.75):
            q = a.lerp(b, t)
            ball(q, (0.125, 0.125, 0.085), BRONZE, 0.016, rot=(b - a).to_track_quat("Z", "Y").to_euler())
    ball(e, (0.15,) * 3, BRONZE_D, 0.022)
    claw(w, s, spread)
    return w


def c_robot(mood):
    box((0, 0, 0.50), (1.55, 1.05, 2.0), BRONZE, 0.20, 0.034)
    box((0, 0, -0.95), (1.45, 0.95, 1.1), BRONZE_D, 0.12, 0.030)
    box((0, -0.55, 0.62), (1.10, 0.08, 0.90), BRONZE_D, 0.08, 0.02)
    ball((-0.24, -0.62, 0.82), (0.23, 0.05, 0.23), CREAM, 0.022)  # meteran baterai
    a = {"idle": -0.3, "happy": 0.9, "angry": -1.15}[mood]
    tube([(-0.24, -0.69, 0.80), (-0.24 + 0.17 * math.sin(a), -0.69, 0.80 + 0.17 * math.cos(a))], 0.026, RED, 0.008)
    for k, m in enumerate((LED_R, LED_Y, LED)):
        ball((0.16 + k * 0.17, -0.62, 0.92), (0.065, 0.05, 0.065), m, 0.014)
    for k in range(3):
        box((0.32, -0.62, 0.66 - k * 0.14), (0.46, 0.05, 0.07), STEEL_D, 0.025, 0.012)
    for x in (-0.65, 0.65):
        for z in (0.0, 1.30):
            bolt(x, -0.56, z)
    for x, z, r in ((0.52, 0.10, 0.17), (0.64, 0.24, 0.09), (-0.58, 1.20, 0.13), (-0.40, 0.02, 0.11)):
        ball((x, -0.53, z), (r, 0.02, r * 0.7), RUST, 0)
    lathe([(0, 0), (0.34, 0), (0.30, 0.30), (0, 0.30)], (0, 0, 1.45), STEEL_D, 0.026)
    for z in (1.55, 1.65):
        torus((0, 0, z), 0.33, 0.035, STEEL, 0.01)
    lean = {"idle": 0, "happy": -5, "angry": 3}[mood]

    def head_():
        box((0, 0, 0), (1.80, 1.20, 1.38), BRONZE, 0.22, 0.034)
        box((0, -0.62, -0.02), (1.42, 0.08, 1.00), BRONZE_D, 0.14, 0.022)
        box((0, -0.68, -0.02), (1.24, 0.06, 0.84), SCREEN, 0.10, 0.016)
        y = -0.73
        for s in (-1, 1):
            x = s * 0.30
            if mood == "idle":
                box((x, y, 0.07), (0.26, 0.04, 0.30), LED, 0.07, 0)
                ball((x - 0.05, y - 0.04, 0.14), (0.045, 0.02, 0.05), WHITE, 0)
            elif mood == "happy":
                tube([(x - 0.16, y, 0.02), (x, y, 0.20), (x + 0.16, y, 0.02)], 0.05, LED, 0)
            else:
                prism([(-s * 0.17, -0.02), (-s * 0.17, 0.09), (s * 0.17, 0.22), (s * 0.17, -0.08), (0, -0.10)], 0.04, (x, y, 0.02), LED_R, outline=0, bevel=0.02)
        if mood == "idle":
            for k in range(5):
                box((-0.24 + k * 0.12, y, -0.26), (0.08, 0.04, 0.09), LED, 0.015, 0)
        elif mood == "happy":
            prism([(-0.30, -0.15), (0.30, -0.15), (0.20, -0.33), (-0.20, -0.33)], 0.04, (0, y, 0), LED, outline=0, bevel=0.04)
        else:
            tube([(-0.32, y, -0.31), (-0.16, y, -0.19), (0, y, -0.31), (0.16, y, -0.19), (0.32, y, -0.31)], 0.035, LED_R, 0)
        for x in (-0.76, 0.76):
            for z in (-0.53, 0.53):
                bolt(x, -0.63, z)
        for x, z, r in ((0.55, 0.56, 0.13), (0.68, 0.45, 0.08), (-0.72, -0.30, 0.09)):
            ball((x, -0.61, z), (r, 0.02, r * 0.7), RUST, 0)
        for s in (-1, 1):  # telinga baut
            ball((s * 0.95, 0, 0), (0.14, 0.30, 0.30), STEEL_D, 0.026)
            ball((s * 1.07, 0, 0), (0.10, 0.17, 0.17), STEEL, 0.018)
        lathe([(0, 0), (0.24, 0), (0.18, 0.14), (0, 0.15)], (0, 0, 0.68), STEEL_D, 0.022)
        bend = {"idle": 0.22, "happy": 0.0, "angry": 0.40}[mood]
        tube([(0, 0, 0.75), (-0.10, 0, 1.02), (bend * 0.6, 0, 1.12), (bend, 0, 1.36)], 0.045, STEEL, 0.018)
        ball((bend, 0, 1.44), (0.15,) * 3, LED_Y if mood == "happy" else LED_R, 0.024)
        ball((bend - 0.05, -0.13, 1.49), (0.04,) * 3, WHITE, 0)
        if mood == "angry":  # uap
            for x, z, r in ((-0.80, 0.90, 0.17), (-1.04, 1.08, 0.13), (-1.20, 0.86, 0.10), (0.92, 0.92, 0.15), (1.12, 1.10, 0.10)):
                ball((x, 0, z), (r, r * 0.6, r), GREY, 0.02)
        if mood == "happy":
            for x, z, r in ((-0.85, 1.05, 0.15), (0.80, 1.20, 0.11)):
                star((x, -0.3, z), r, LED_Y)
    placed(head_, (0, 0, 2.42), lean=lean)

    if mood == "idle":
        r_arm(-1, (1.20, -0.2, 0.60), (0.95, -0.75, 0.60))
        r_arm(1, (1.20, -0.2, 0.60), (0.95, -0.75, 0.60))
    elif mood == "happy":
        r_arm(-1, (1.28, -0.3, 1.00), (1.32, -0.55, 1.55), 0.09)
        r_arm(1, (1.28, -0.3, 1.00), (1.32, -0.55, 1.55), 0.09)
    else:
        r_arm(-1, (1.30, -0.35, 0.90), (1.00, -0.85, 1.05), 0.0)
        r_arm(1, (1.30, -0.35, 0.90), (1.00, -0.85, 1.05), 0.0)


# ---------------------------------------------------------------- hantu kecil
def c_ghost(mood):
    setg(HZ=2.34, HA=0.98, HB=0.975, HC=0.93)
    # badan menyatu dengan kepala, meruncing jadi ekor
    lathe([(0, 0.95), (0.20, 1.0), (0.46, 1.20), (0.70, 1.55), (0.90, 1.98), (0.96, 2.36), (0.90, 2.74), (0.70, 3.04), (0.38, 3.21), (0, 3.26)],
          (0, 0.02, 0), SPIRIT, 0.034)
    swing = {"idle": 1.0, "happy": 1.25, "angry": 0.9}[mood]
    tube([(0, 0.05, 1.30), (-0.05, 0.02, 0.80), (0.28 * swing, -0.05, 0.45), (0.80 * swing, -0.1, 0.42), (1.02 * swing, -0.1, 0.80)],
         0.40, SPIRIT, 0.03, [1.2, 0.95, 0.66, 0.38, 0.03])
    for x, z, r in ((-0.90, 0.55, 0.13), (-1.14, 0.92, 0.08)):
        ball((x, -0.3, z), (r, r, r), SPIRIT_D, 0.02)
    tube([(0.02, -0.1, 3.18), (0.05, -0.1, 3.52), (0.34, -0.1, 3.66), (0.45, -0.1, 3.50)], 0.14, SPIRIT, 0.026, [1.2, 0.8, 0.5, 0.05])  # jambul arwah
    for s in (-1, 1):
        on_face(0, s * 0.56, -0.20, (0.15, 0.025, 0.085), PINK, -0.005, 0)

    def big_eye(x, h):
        on_face(0, x, 0.04, (0.16, 0.05, h), DARK, 0.01, 0.012)
        on_face(0, x - 0.05, 0.04 + h * 0.4, (0.055, 0.015, 0.065), WHITE, 0.065, 0)
        on_face(0, x + 0.05, 0.04 - h * 0.45, (0.028, 0.01, 0.03), WHITE, 0.065, 0)

    brow = rgb("6C78B4", "4A5290", "8E9AD0")
    if mood == "idle":  # pemalu: melirik, alis turun
        for s in (-1, 1):
            big_eye(s * 0.32, 0.23)
        brows(mood, brow, ex=0.32, ez=0.10, r=0.038, worried=True)
        on_face(0, 0, -0.34, (0.075, 0.03, 0.07), MOUTH, 0.015, 0.016)
    elif mood == "happy":
        eyes(mood, ex=0.32, ez=0.04, k=1.1)
        brows(mood, brow, ex=0.32, ez=0.10, r=0.038)
        grin(-0.36, 0.95, teeth=False)
    else:
        for s in (-1, 1):
            big_eye(s * 0.32, 0.16)
        brows(mood, brow, ex=0.32, ez=0.02, r=0.055)
        stroke(0, [(-0.24, -0.44), (-0.12, -0.34), (0.0, -0.43), (0.12, -0.34), (0.24, -0.44)], 0.042, MOUTH, 0.045, outline=0.01)
        for s in (-1, 1):  # air mata
            tube([(s * 0.44, face_y(0.44, -0.12, 0.05), HZ - 0.10), (s * 0.50, face_y(0.5, -0.36, 0.08), HZ - 0.38)], 0.07, ICE, 0.016, [0.3, 1.0])
            ball((s * 0.50, face_y(0.5, -0.36, 0.08), HZ - 0.40), (0.085, 0.06, 0.09), ICE, 0.016)
        vein(1.20, HZ + 0.78, -0.6, PURPLE)

    def stub(s, elbow, end):
        tube([(s * 0.78, -0.1, 1.82), (s * elbow[0], elbow[1], elbow[2]), (s * end[0], end[1], end[2])], 0.20, SPIRIT, 0.028, [1.1, 0.9, 0.6])
        ball((s * end[0], end[1], end[2]), (0.135,) * 3, SPIRIT, 0.024)

    if mood == "idle":
        for s in (-1, 1):
            stub(s, (1.00, -0.55, 1.45), (0.26, -0.92, 1.48))
    elif mood == "happy":
        for s in (-1, 1):
            stub(s, (1.20, -0.3, 1.95), (1.40, -0.45, 2.40))
        for x, z, r in ((-1.38, 1.55, 0.13), (1.32, 3.30, 0.15), (-1.20, 3.25, 0.10)):
            star((x, -0.6, z), r, ICE)
    else:
        for s in (-1, 1):
            stub(s, (1.24, -0.4, 1.55), (1.06, -0.85, 2.02))


# ---------------------------------------------------------------- putri bulan
def crescent(c, r, mat, rot=0.0, outline=0.022, depth=0.14):
    pts = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(140, 401, 10)]
    for i in range(1, 14):  # lengkung dalam dari tanduk kanan ke kiri
        t = math.radians(12 - i * (204 / 14))
        pts.append((0.782 * r * math.cos(t), 0.482 * r + 0.782 * r * math.sin(t)))
    k, q = math.cos(rot), math.sin(rot)
    prism([(x * k - z * q, x * q + z * k) for x, z in pts], depth, c, mat, outline=outline, bevel=0.02)


def c_princess(mood):
    setg(HZ=2.34, HA=0.80, HB=0.72, HC=0.78)
    # rambut panjang di belakang
    ball((0, 0.28, HZ + 0.02), (0.98, 0.60, 0.98), HAIR_P, 0.032)
    for s in (-1, 1):
        for x, x2, z2, r in ((0.66, 0.92, -1.75, 0.27), (0.78, 1.28, -1.45, 0.22), (0.50, 0.62, -1.95, 0.24)):
            tube([(s * x, 0.25, HZ + 0.1), (s * (x + 0.36), 0.22, HZ - 0.7), (s * x2, 0.12, HZ + z2), (s * (x2 + 0.22), 0.05, HZ + z2 - 0.05)],
                 r, HAIR_P, 0.028, [1.0, 1.05, 0.7, 0.05])
    # jubah biru malam berkerah tinggi
    for s in (-1, 1):
        prism([(s * 0.10, -1.4), (s * 1.20, -1.4), (s * 0.88, 1.20), (s * 1.18, 2.05), (s * 0.34, 1.52)], 0.12, (0, 0.34, 0), NAVY, outline=0.032, bevel=0.04)
        tube([(s * 0.36, 0.24, 1.55), (s * 1.17, 0.24, 2.04), (s * 0.90, 0.24, 1.22)], 0.04, SILVER, 0.012)
    torso(SILVER, 0.90, 1.58)
    prism([(-0.30, -1.4), (0.30, -1.4), (0.10, 0.62), (-0.10, 0.62)], 0.08, (0, -0.70, 0), NAVY, outline=0.018, bevel=0.03)
    for x, z, r in ((-0.10, 0.12, 0.08), (0.11, -0.10, 0.06), (0.02, 0.36, 0.05), (-0.50, 0.30, 0.09), (0.52, 0.05, 0.08)):
        star((x, -0.76, z), r, LED_Y, 0.006)
    torus((0, 0, 0.66), 0.66, 0.07, NAVY, 0.016)
    for s in (-1, 1):
        lathe([(0, 0.24), (0.17, 0.20), (0.30, 0.02), (0.27, -0.14), (0.14, -0.20), (0, -0.20)], (s * 0.62, -0.05, 1.24), ICE, 0.028)
        torus((s * 0.62, -0.05, 1.06), 0.19, 0.045, SILVER, 0.012)
    torus((0, -0.05, 1.56), 0.29, 0.045, SILVER, 0.012)
    crescent(Vector((0, -0.74, 1.24)), 0.17, GOLD, 0.0, 0.016, 0.08)
    skull_base(PALE)
    for s in (-1, 1):  # poni belah tengah
        tube([(s * 0.04, -0.52, HZ + 0.74), (s * 0.46, -0.62, HZ + 0.50), (s * 0.74, -0.42, HZ + 0.10), (s * 0.80, -0.3, HZ - 0.42), (s * 0.72, -0.34, HZ - 0.74)],
             0.17, HAIR_P, 0.024, [0.7, 1.1, 1.0, 0.75, 0.05])
        star((s * 0.90, -0.40, HZ - 0.30), 0.13, SILVER, 0.012)
    iris = rgb("8A7BE8", "4E45A8", "B9ADFF")
    eyes(mood, iris, ex=0.29, ez=0.02, k=1.0, lid=ROSE if mood == "idle" else None)
    for s in (-1, 1):
        if mood != "happy":
            stroke(0, [(s * 0.43, 0.10), (s * 0.54, 0.19)], 0.026, DARK, 0.09, [1.0, 0.1])
    brows(mood, HAIR_P, ex=0.29, ez=0.03, r=0.036, lift=0.12)
    on_face(0, 0, -0.16, (0.08, 0.08, 0.07), PALE, 0.02, 0.014)
    if mood == "happy":
        grin(-0.40, 0.80, teeth=False)
    elif mood == "idle":
        stroke(0, [(-0.12, -0.39), (0.0, -0.37), (0.13, -0.33)], 0.042, RED, 0.04, [0.6, 1.2, 0.5], 0.008)
    else:
        frown(-0.40, 0.72, 0.044)
        vein(-1.20, HZ + 0.55, -0.45)
    # mahkota sabit
    tube([(-0.66, -0.30, HZ + 0.66), (-0.36, -0.56, HZ + 0.76), (0, -0.64, HZ + 0.78), (0.36, -0.56, HZ + 0.76), (0.66, -0.30, HZ + 0.66)], 0.055, SILVER, 0.016)
    for x, z, r in ((-0.36, 0.80, 0.10), (0.36, 0.80, 0.10)):
        star((x, -0.66, HZ + z + 0.06), r, ICE, 0.012)
    crescent(Vector((0, -0.46, HZ + 1.20)), 0.42, GOLD, 0.0, 0.026, 0.14)
    ball((0, -0.56, HZ + 0.76), (0.11, 0.07, 0.12), ICE, 0.018)

    def fan(p, lean, spread):
        def make():
            n = 8
            pts = [(0, 0)] + [(0.72 * math.cos(math.radians(a)), 0.72 * math.sin(math.radians(a)))
                              for a in [90 + spread - 2 * spread * i / n for i in range(n + 1)]]
            prism(pts, 0.05, (0, 0, 0), NAVY, outline=0.022, bevel=0.01)
            for x, z in pts[1:]:
                tube([(0, -0.04, 0), (x * 0.95, -0.04, z * 0.95)], 0.02, SILVER, 0)
            ball((0, -0.05, 0), (0.07,) * 3, GOLD, 0.014)
            crescent(Vector((0, -0.07, 0.48)), 0.12, GOLD, 0.0, 0.008, 0.03)
        placed(make, p, lean=lean)

    sh = (0.62, -0.02, 1.22)
    if mood == "idle":
        p = limb(-1, sh, (0.98, -0.2, 0.70), (0.80, -0.78, 0.90), ICE, SILVER, PALE, True, 0.85)
        fan(p + Vector((0, -0.12, 0.05)), -16, 62)
        limb(1, sh, (0.98, -0.3, 0.72), (0.44, -0.90, 0.66), ICE, SILVER, PALE, False, 0.85)
    elif mood == "happy":
        limb(-1, sh, (0.96, -0.3, 0.80), (0.42, -0.88, 1.10), ICE, SILVER, PALE, True, 0.85)
        limb(1, sh, (0.96, -0.3, 0.80), (0.42, -0.88, 1.10), ICE, SILVER, PALE, True, 0.85)
        for x, z, r in ((-1.34, 2.6, 0.16), (1.36, 3.0, 0.12), (1.40, 1.85, 0.09), (-1.36, 1.6, 0.08)):
            star((x, -0.7, z), r, LED_Y)
    else:
        p = limb(-1, sh, (1.06, -0.3, 0.85), (1.00, -0.75, 1.20), ICE, SILVER, PALE, True, 0.85)
        fan(p + Vector((0, -0.12, 0.05)), -35, 20)
        limb(1, sh, (1.14, -0.35, 1.00), (1.10, -0.75, 1.58), ICE, SILVER, PALE, False, 0.85)


# ---------------------------------------------------------------- render
CHARS = {"farmer": c_farmer, "knight": c_knight, "witch": c_witch, "goblin": c_goblin, "granny": c_granny,
         "dragon": c_dragon, "pirate": c_pirate, "robot": c_robot, "ghost": c_ghost, "princess": c_princess}
ALPHA = {"ghost": 0.86}  # hantu tembus pandang
# naikkan karakter sejauh ruang di atas kepalanya, supaya properti tidak tertutup meja toko
LIFT = {"farmer": 0.45, "knight": 0.2, "witch": 0.1, "goblin": 0.35, "granny": 0.45, "dragon": 0.45,
        "pirate": 0.45, "robot": 0.35, "ghost": 0.5, "princess": 0.45}


def downscale(src, dst, alpha=1.0):
    """Perkecil 2x dengan alpha premultiplied supaya tepi tidak berhalo."""
    im = bpy.data.images.load(src)
    a = np.empty(W * H * 16, dtype=np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    a = a.reshape(H * 2, W * 2, 4)
    a[..., :3] *= a[..., 3:]
    b = a.reshape(H, 2, W, 2, 4).mean(axis=(1, 3))
    b[..., :3] /= np.maximum(b[..., 3:], 1e-6)
    b[..., 3] *= alpha
    edges = {"atas": b[-1, :, 3], "kiri": b[:, 0, 3], "kanan": b[:, -1, 3]}
    for name, e in edges.items():
        if e.max() > 0.05:
            print("PERINGATAN: terpotong di", name, os.path.basename(dst))
    out = bpy.data.images.new("out", W, H, alpha=True)
    out.pixels.foreach_set(b.ravel().astype(np.float32))
    out.filepath_raw, out.file_format = dst, "PNG"
    out.save()
    bpy.data.images.remove(out)


cam = bpy.data.cameras.new("cam")
cam.type, cam.ortho_scale = "ORTHO", SCALE
co = bpy.data.objects.new("cam", cam)
sc.collection.objects.link(co)
sc.camera = co
tilt = math.radians(20)
co.rotation_euler = (math.radians(70), 0, 0)
co.location = Vector((0, 0, AIM_Z)) + Vector((0, -14 * math.cos(tilt), 14 * math.sin(tilt)))
setup_render()
sc.render.resolution_x, sc.render.resolution_y = W * 2, H * 2
tmp = os.path.join(bpy.app.tempdir, "besar.png")
os.makedirs(OUT, exist_ok=True)
for cid, fn in CHARS.items():
    if ONLY and cid not in ONLY:
        continue
    for mood in ("idle", "happy", "angry"):
        setg(**DEF)
        random.seed(11)
        before = set(sc.collection.objects)
        fn(mood)
        lift_parts(before, Matrix.Translation((0, 0, LIFT[cid])))
        sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        downscale(tmp, os.path.join(OUT, f"customer_{cid}_{mood}_01.png"), ALPHA.get(cid, 1.0))
        for o in [o for o in sc.collection.objects if o not in before]:
            bpy.data.objects.remove(o, do_unlink=True)
        print("OK", cid, mood, flush=True)
print("SELESAI")
