"""Karakter Petani: diam, senang, marah.
blender --background --factory-startup --python petani.py -- <folder_hasil>
"""
import bpy, math, os, random, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from studio import *  # material dan bentuk, sama dengan uji gaya

OUT = sys.argv[sys.argv.index("--") + 1]
random.seed(11)

SKIN = toon("F2B48C", "C4766E", "FFD6B5")
BLUSH = toon("F08C7E", "C4656C", "FFAA9C")
HAIR = toon("7A4A33", "4A2A3C", "A86C45")
STRAW = toon("E9C46A", "B4844A", "FFE6A0", rim="FFF2C0")
STRAW_D = toon("CFA24E", "98693C", "EBC676")
SHIRT = toon("7DBB62", "487A5A", "A9DD85")
PANTS = toon("8A5A3B", "5B3550", "B77F52")
WHITE = toon("FFFFFF", "D5CCE0", "FFFFFF")
IRIS = toon("6B4226", "3F2430", "8F5C36")
DARK = toon("2E1C30", "1F1222", "4A3050")
MOUTH = toon("7E2A3E", "55192F", "9C3A50")
TONGUE = toon("E86A78", "B24560", "FF95A0")
SCARF = toon("E4586E", "9E2A55", "FF8E9C")

HZ, HA, HB, HC = 2.36, 0.86, 0.76, 0.80  # pusat dan jari-jari kepala


def face_y(x, dz, lift=0.0):
    return -HB * math.sqrt(max(0.02, 1 - (x / HA) ** 2 - (dz / HC) ** 2)) - lift


def on_face(cx, x, dz, scale, mat, lift=0.0, outline=0.01):
    y = face_y(x, dz, lift)
    o = ball((cx + x, y, HZ + dz), scale, mat, outline)
    o.rotation_euler = (math.atan2(dz, HB * 2.2) * -1, 0, math.atan2(x, -face_y(x, dz)) * 0.8)
    return o


def stroke(cx, pts, r, mat, lift=0.03, taper=None, outline=0.0):
    tube([(cx + x, face_y(x, dz, lift), HZ + dz) for x, dz in pts], r, mat, outline, taper)


def hand(p, s, open_=True):
    p = Vector(p)
    if open_:  # telapak terbuka, jari terpisah
        ball(p, (0.17, 0.11, 0.18), SKIN, 0.022)
        for dx, dz in ((-0.17, 0.30), (0.0, 0.38), (0.17, 0.31)):
            tube([p + Vector((dx * 0.45, -0.03, 0.09)), p + Vector((dx, -0.04, dz))], 0.055, SKIN, 0.018, [1.15, 0.95])
            ball(p + Vector((dx, -0.04, dz)), (0.054,) * 3, SKIN, 0.018)
        tube([p + Vector((-s * 0.10, -0.05, -0.02)), p + Vector((-s * 0.31, -0.07, 0.11))], 0.062, SKIN, 0.018)
        ball(p + Vector((-s * 0.31, -0.07, 0.11)), (0.062,) * 3, SKIN, 0.018)
    else:  # mengepal: lipatan jari mendatar
        ball(p, (0.19, 0.15, 0.17), SKIN, 0.022)
        for k in range(3):
            z = 0.08 - k * 0.078
            tube([p + Vector((-0.09, -0.14, z)), p + Vector((0.09, -0.14, z))], 0.038, SKIN, 0.011)
        tube([p + Vector((-s * 0.13, -0.10, 0.10)), p + Vector((-s * 0.02, -0.19, 0.0))], 0.052, SKIN, 0.013)

def arm(cx, s, elbow, wrist, fist=False):
    sh = Vector((cx + s * 0.58, 0.02, 1.34))
    e, w = Vector((cx + s * elbow[0], elbow[1], elbow[2])), Vector((cx + s * wrist[0], wrist[1], wrist[2]))
    ball(sh, (0.24, 0.23, 0.23), SHIRT, 0.026)
    tube([sh, e], 0.19, SHIRT, 0.026, [1.1, 0.95])
    tube([e, w], 0.125, SKIN, 0.024, [1.1, 0.8])
    ball(e, (0.205,) * 3, SHIRT, 0.022)
    hand(w + (w - e).normalized() * 0.12, s, not fist)


def hat(cx, tilt, lean):
    parts = []
    before = set(sc.collection.objects)
    lathe([(0, 0.02), (0.82, 0.04), (1.22, -0.02), (1.40, 0.05), (1.38, 0.11), (1.16, 0.08), (0.80, 0.13), (0, 0.12)],
          (0, 0, 0), STRAW, 0.028)
    lathe([(0.80, 0.08), (0.74, 0.40), (0.62, 0.60), (0.34, 0.70), (0, 0.72)], (0, 0, 0), STRAW, 0.028)
    lathe([(0.815, 0.12), (0.80, 0.22), (0.765, 0.32), (0.73, 0.31)], (0, 0, 0), SCARF, 0.014)
    for r, z in ((0.92, 0.125), (1.07, 0.095), (1.24, 0.095)):
        torus((0, 0, z), r, 0.012, STRAW_D, 0)
    for r, z in ((0.68, 0.50), (0.50, 0.65)):
        torus((0, 0, z), r, 0.012, STRAW_D, 0)
    for i in range(46):  # jerami mencuat di tepi
        a = 2 * math.pi * i / 46 + random.uniform(-0.05, 0.05)
        r1 = random.uniform(1.46, 1.58)
        tube([(1.32 * math.cos(a), 1.32 * math.sin(a), 0.07),
              (r1 * math.cos(a), r1 * math.sin(a), random.uniform(0.0, 0.13))],
             0.022, STRAW if i % 3 else STRAW_D, 0.009, [1.0, 0.15])
    parts = [o for o in sc.collection.objects if o not in before]
    bpy.context.view_layer.update()
    from mathutils import Matrix
    m = Matrix.Translation((cx, 0.14, HZ + 0.49)) @ Matrix.Rotation(lean, 4, "Y") @ Matrix.Rotation(tilt, 4, "X")
    for o in parts:
        o.matrix_world = m @ o.matrix_world


def body(cx):
    lathe([(0, 0.0), (0.80, 0.0), (0.78, 0.45), (0.68, 0.95), (0.66, 1.25), (0.50, 1.52), (0.24, 1.66), (0, 1.66)],
          (cx, 0, 0), SHIRT, 0.032)
    lathe([(0.815, 0.0), (0.805, 0.30), (0.775, 0.62), (0.72, 0.66), (0, 0.66)], (cx, 0, 0), PANTS, 0.026)
    torus((cx, 0, 0.64), 0.765, 0.04, HAIR, 0.012)
    bib = [(-0.40, 0.55), (0.40, 0.55), (0.34, 1.20), (-0.34, 1.20)]
    prism(bib, 0.1, (cx, -0.74, 0), PANTS, outline=0.024, bevel=0.04)
    prism([(-0.21, 0.70), (0.21, 0.70), (0.21, 0.94), (-0.21, 0.94)], 0.04, (cx, -0.81, 0), PANTS, bevel=0.03)
    prism([(-0.09, -0.09), (0.09, -0.08), (0.08, 0.09), (-0.08, 0.08)], 0.02, (cx + 0.2, -0.845, 0.58), STRAW_D, bevel=0.008)
    for k in range(6):  # jahitan saku
        ball((cx - 0.16 + k * 0.064, -0.838, 0.90), (0.018, 0.008, 0.008), STRAW, 0)
    for s in (-1, 1):
        tube([(cx + s * 0.30, -0.78, 1.16), (cx + s * 0.40, -0.66, 1.42), (cx + s * 0.40, -0.28, 1.60)], 0.085, PANTS, 0.022)
        ball((cx + s * 0.29, -0.82, 1.12), (0.078, 0.04, 0.078), STRAW, 0.014)
    # syal merah
    torus((cx, 0, 1.64), 0.30, 0.10, SCARF, 0.022)
    prism([(-0.26, 0.10), (0.26, 0.10), (0.0, -0.30)], 0.07, (cx, -0.60, 1.50), SCARF, rot=(math.radians(-22), 0, 0), bevel=0.025)
    ball((cx, -0.56, 1.60), (0.12, 0.09, 0.09), SCARF, 0.016)


def head(cx, mood):
    ball((cx, 0, HZ), (HA, HB, HC), SKIN, 0.032)
    for s in (-1, 1):
        ball((cx + s * 0.85, 0.02, HZ - 0.08), (0.14, 0.09, 0.19), SKIN, 0.024)
        ball((cx + s * 0.88, -0.07, HZ - 0.08), (0.06, 0.03, 0.10), BLUSH, 0)
        for x, z, r in ((0.78, 0.22, 0.20), (0.74, 0.05, 0.14), (0.66, 0.38, 0.20)):
            ball((cx + s * x, -0.12, HZ + z), (r, r * 1.1, r), HAIR, 0.02)
        on_face(cx, s * 0.50, -0.20, (0.15, 0.022, 0.085), BLUSH, -0.005, 0)
    for x, z, a in ((-0.34, 0.60, 0.3), (-0.02, 0.66, -0.2), (0.30, 0.61, -0.45)):  # poni
        tube([(cx + x, face_y(x, z) + 0.06, HZ + z + 0.12), (cx + x + a * 0.25, face_y(x, z - 0.12, 0.07), HZ + z - 0.05),
              (cx + x + a * 0.5, face_y(x, z - 0.2, 0.05), HZ + z - 0.2)], 0.12, HAIR, 0.018, [1.0, 0.8, 0.1])
    for x, z in ((-0.46, -0.10), (-0.38, -0.17), (-0.54, -0.18), (0.46, -0.10), (0.38, -0.17), (0.54, -0.18)):
        on_face(cx, x, z, (0.018, 0.01, 0.018), HAIR, 0.022, 0)

    for s in (-1, 1):
        ex, ez = s * 0.30, 0.04
        if mood == "happy":
            stroke(cx, [(ex - 0.15, ez - 0.03), (ex, ez + 0.11), (ex + 0.15, ez - 0.03)], 0.04, DARK, 0.03, [0.5, 1.2, 0.5])
        else:
            h = 0.20 if mood == "idle" else 0.14
            on_face(cx, ex, ez, (0.165, 0.055, h), WHITE, 0.0, 0.016)
            on_face(cx, ex - s * 0.015, ez - 0.01, (0.105, 0.035, h * 0.68), IRIS, 0.045, 0.006)
            on_face(cx, ex - s * 0.02, ez - 0.015, (0.058, 0.02, h * 0.40), DARK, 0.075, 0)
            on_face(cx, ex - 0.055, ez + h * 0.32, (0.038, 0.012, 0.040), WHITE, 0.095, 0)
            on_face(cx, ex + 0.03, ez - h * 0.30, (0.018, 0.008, 0.018), WHITE, 0.095, 0)
        # alis
        if mood == "angry":
            stroke(cx, [(ex - s * 0.19, ez + 0.14), (ex + s * 0.02, ez + 0.24), (ex + s * 0.18, ez + 0.31)], 0.055, HAIR, 0.11, [1.0, 1.0, 0.6], 0.012)
        else:
            up = 0.05 if mood == "happy" else 0.0
            stroke(cx, [(ex - 0.15, ez + 0.28 + up), (ex, ez + 0.33 + up), (ex + 0.15, ez + 0.28 + up)], 0.042, HAIR, 0.05, [0.6, 1.0, 0.6], 0.01)
    on_face(cx, 0, -0.14, (0.13, 0.12, 0.11), SKIN, 0.02, 0.018)

    if mood == "happy":
        pts = [(-0.27, 0.11), (0.27, 0.11), (0.23, -0.01), (0.13, -0.11), (0.0, -0.145), (-0.13, -0.11), (-0.23, -0.01)]
        prism(pts, 0.06, (cx, face_y(0, -0.42, 0.015), HZ - 0.43), MOUTH, outline=0.018, bevel=0.015)
        prism([(-0.23, 0.10), (0.23, 0.10), (0.21, 0.05), (-0.21, 0.05)], 0.02, (cx, face_y(0, -0.42, 0.06), HZ - 0.43), WHITE, outline=0, bevel=0)
        ball((cx + 0.02, face_y(0, -0.5, 0.045), HZ - 0.53), (0.11, 0.025, 0.045), TONGUE, 0)
    elif mood == "idle":
        stroke(cx, [(-0.22, -0.34), (0.0, -0.45), (0.22, -0.34)], 0.032, MOUTH, 0.035, [0.6, 1.1, 0.6])
        # sehelai jerami di mulut
        y = face_y(0.18, -0.38, 0.05)
        tube([(cx + 0.14, y, HZ - 0.39), (cx + 0.50, y - 0.22, HZ - 0.44), (cx + 0.80, y - 0.30, HZ - 0.36)], 0.022, STRAW, 0.012)
        for dx, dz in ((0.14, 0.07), (0.17, 0.0), (0.11, 0.12)):
            tube([(cx + 0.78, y - 0.30, HZ - 0.36), (cx + 0.80 + dx, y - 0.32, HZ - 0.36 + dz)], 0.03, STRAW_D, 0.01, [1.0, 0.1])
    else:
        stroke(cx, [(-0.22, -0.48), (-0.08, -0.36), (0.08, -0.36), (0.22, -0.48)], 0.048, MOUTH, 0.04, [0.6, 1.2, 1.2, 0.6], 0.01)
        for a in range(4):  # urat marah
            t = math.radians(45 + 90 * a)
            c = Vector((cx - 1.18, -0.5, HZ + 0.22))
            d, n = Vector((math.cos(t), 0, math.sin(t))), Vector((-math.sin(t), 0, math.cos(t)))
            tube([c + d * 0.09 + n * 0.12, c + d * 0.07, c + d * 0.09 - n * 0.12], 0.035, SCARF, 0.014)


def basket(cx):
    c = Vector((cx - 0.90, -0.72, 0.62))
    lathe([(0, -0.34), (0.30, -0.33), (0.42, -0.08), (0.45, 0.10), (0.39, 0.11), (0, 0.04)], c, WOOD, 0.026)
    for z, r in ((-0.22, 0.375), (-0.08, 0.43), (0.11, 0.45)):
        torus((c.x, c.y, c.z + z), r, 0.034, CORK, 0.012)
    for i in range(12):
        a = 2 * math.pi * i / 12
        tube([(c.x + 0.31 * math.cos(a), c.y + 0.31 * math.sin(a), c.z - 0.31),
              (c.x + 0.455 * math.cos(a), c.y + 0.455 * math.sin(a), c.z + 0.09)], 0.022, BARK, 0)
    tube([(c.x - 0.40, c.y, c.z + 0.12), (c.x, c.y, c.z + 0.64), (c.x + 0.40, c.y, c.z + 0.12)], 0.05, CORK, 0.018)
    for x, z, r in ((-0.18, 0.20, 0.17), (0.17, 0.24, 0.14)):
        lathe([(0, 0.0), (0.07, 0.0), (0.06, 0.14), (0, 0.15)], (c.x + x, c.y - 0.05, c.z + z - 0.14), CREAM, 0.016, 24)
        lathe([(0, r * 0.75), (r * 0.7, r * 0.5), (r, 0.02), (r * 0.6, -0.01), (0, 0.0)], (c.x + x, c.y - 0.05, c.z + z), RED, 0.018, 32)
    for a in (-0.5, 0.1, 0.6):
        tube([(c.x + a * 0.3, c.y + 0.1, c.z + 0.05), (c.x + a * 0.6, c.y + 0.1, c.z + 0.48)], 0.05, GREEN, 0.014, [1.0, 0.1])


def farmer(cx, mood):
    before = set(sc.collection.objects)
    body(cx)
    head(cx, mood)
    if mood == "idle":
        arm(cx, -1, (0.98, -0.1, 0.82), (0.88, -0.72, 1.13), fist=True)
        arm(cx, 1, (0.98, -0.05, 0.80), (0.92, -0.50, 0.45))
        basket(cx)
        hat(cx, math.radians(-20), math.radians(-5))
    elif mood == "happy":
        arm(cx, -1, (1.10, -0.30, 1.10), (1.30, -0.55, 1.70))
        arm(cx, 1, (1.10, -0.30, 1.10), (1.30, -0.55, 1.70))
        hat(cx, math.radians(-26), math.radians(7))
    else:
        arm(cx, -1, (1.14, -0.35, 1.05), (0.98, -0.85, 1.40), fist=True)
        arm(cx, 1, (1.14, -0.35, 1.05), (0.98, -0.85, 1.40), fist=True)
        hat(cx, math.radians(-14), 0)
    return [o for o in sc.collection.objects if o not in before]


moods = ["idle", "happy", "angry"]
groups = {m: farmer((i - 1) * 3.9, m) for i, m in enumerate(moods)}

cam = bpy.data.cameras.new("cam")
cam.type = "ORTHO"
co = bpy.data.objects.new("cam", cam)
sc.collection.objects.link(co)
sc.camera = co
co.rotation_euler = (math.radians(70), 0, 0)


def aim(x):
    t = Vector((x, 0, 1.86))
    co.location = t + Vector((0, -14 * math.cos(math.radians(20)), 14 * math.sin(math.radians(20))))


setup_render()


def render(path, w, h, scale, x):
    cam.ortho_scale = scale
    aim(x)
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


render(os.path.join(OUT, "contoh_petani.png"), 2000, 800, 11.4, 0)
sprites = os.path.join(HERE, "hasil")
for i, m in enumerate(moods):
    for n, objs in groups.items():
        for o in objs:
            o.hide_render = n != m
    render(os.path.join(sprites, f"customer_farmer_{m}_01.png"), 512, 768, 5.1, (i - 1) * 3.9)
for objs in groups.values():
    for o in objs:
        o.hide_render = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "petani.blend"))
print("SELESAI")
