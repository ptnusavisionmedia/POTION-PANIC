"""Efek 256x256 berurutan (mesh toon beranimasi, tampak depan, 64 px per satuan).
blender --background --factory-startup --python efek.py -- [folder|-] [awalan nama ...]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from umum import *

SMOKE = toon("9C8FBC", "675A8A", "C9BEDD")
SMOKE_D = toon("6E5C92", "463663", "9684B8")
WATER = toon("E4FBFF", "A8D4E8", "FFFFFF")  # netral, bisa diwarnai modulate
YELLOW = toon("FFD447", "F2A02C", "FFF3A0")
WHITE = toon("FFF9E8", "F0DCA8", "FFFFFF")
PINK = toon("F5729A", "B83C72", "FFA8C2", rim="FFC6D8")
PURPLE = toon("A77BF3", "6C4BB8", "D0B5FF")
TOAD = toon("8ED16A", "4E9160", "C6F29A")
BLUE = toon("6F8FE8", "4556A8", "B0C6FF")


def disc_pts(pts, y, mat, depth=0.08, outline=0.04, bevel=0.02):
    return prism(pts, depth, (0, y, 0), mat, outline=outline, bevel=bevel)


def star_shape(x, z, r, mat, rot=0.0, y=0.0, n=4, inner=0.28, outline=0.04):
    if r < 0.05:
        return
    pts = []
    for i in range(2 * n):
        a = math.radians(rot + 90) + i * math.pi / n
        rr = r if i % 2 == 0 else r * inner
        pts.append((x + rr * math.cos(a), z + rr * math.sin(a)))
    disc_pts(pts, y, mat, outline=outline, bevel=0)


def puff(x, z, r, mat, y=0.0, seed=0, outline=0.045):
    """Gumpalan awan: beberapa bola dilebur."""
    if r < 0.05:
        return
    rnd = random.Random(seed)
    balls = [ball((x, y, z), (r * 0.75,) * 3, mat, 0)]
    for k in range(5):
        a = 2 * math.pi * k / 5 + rnd.uniform(-0.4, 0.4)
        rr = r * rnd.uniform(0.42, 0.58)
        balls.append(ball((x + r * 0.6 * math.cos(a), y + rnd.uniform(-0.1, 0.1), z + r * 0.55 * math.sin(a)),
                          (rr,) * 3, mat, 0))
    merged(balls, mat, outline, 0.035, 2)


def drop(x, z, r, ang, mat, y=0.0):
    """Tetesan dengan ekor berlawanan arah gerak (ang = arah gerak)."""
    if r < 0.03:
        return
    dx, dz = math.cos(ang), math.sin(ang)
    tube([(x - dx * r * 2.4, y, z - dz * r * 2.4), (x - dx * r, y, z - dz * r), (x, y, z)], r, mat, 0.035,
         [0.1, 0.6, 1.0])
    ball((x, y, z), (r, r, r), mat, 0.035)


def heart(x, z, s, mat, y=0.0):
    pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48
        hx = 16 * math.sin(t) ** 3
        hz = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x + hx * s / 16, z + hz * s / 16))
    disc_pts(pts, y, mat, depth=0.35, outline=0.055, bevel=0.12)


def splash(f):
    t = (f + 1) / 6
    R = 0.35 + 1.0 * math.sin(t * math.pi / 2)
    if f < 5:
        o = torus((0, 0.3, -0.35), R, 0.11 * (1 - t) + 0.025, WATER, 0.035)
        o.rotation_euler = (math.radians(62), 0, 0)
    for i, (vx, vz) in enumerate(((-1.7, 1.6), (-1.0, 2.7), (-0.3, 2.2), (0.4, 3.0), (1.1, 2.3), (1.75, 1.45))):
        x, z = vx * t * 0.95, -0.35 + vz * t * 1.25 - 1.9 * t * t
        drop(x, z, 0.21 * (1 - 0.7 * t * t) * (1.0 if i % 2 else 0.8), math.atan2(vz * 1.25 - 3.8 * t, vx), WATER)
    if f < 2:
        puff(0, -0.3, 0.55 - 0.15 * f, WATER, -0.2, 3)


def sparkle(f):
    t = f / 8
    for i, (x, z, r) in enumerate(((0.0, 0.15, 1.05), (-1.05, 0.95, 0.6), (1.1, 0.7, 0.7), (-0.85, -0.95, 0.65),
                                   (0.8, -1.05, 0.5), (0.25, 1.4, 0.4), (-1.45, -0.05, 0.35))):
        k = math.sin(math.pi * ((t + i * 0.29) % 1.0))
        star_shape(x, z, r * k, YELLOW if i % 3 else WHITE, rot=90 * ((t + i * 0.29) % 1.0), y=-0.01 * i)


def explosion(f):
    if f < 2:  # kilat bintang
        star_shape(0, 0, (1.25, 1.85)[f], YELLOW, rot=12 * f, n=10, inner=0.45, outline=0.06)
        star_shape(0, 0, (0.8, 1.15)[f], WHITE, rot=30, y=-0.3, n=8, inner=0.5, outline=0)
    elif f < 5:  # bola api
        k = f - 2
        star_shape(0, 0, 1.6 + 0.1 * k, FIRE_O, rot=20 * k, y=0.8, n=9, inner=0.6, outline=0.05)
        puff(0, 0, 1.05 + 0.18 * k, FIRE_O, 0.0, 5, 0.055)
        puff(-0.05, 0.05, 0.75 - 0.05 * k, FIRE_Y, -1.2, 9, 0)
        if k < 2:
            ball((0, -2.0, 0.05), (0.38 - 0.12 * k,) * 3, WHITE, 0)
    else:  # asap menyebar + puing
        t = (f - 4) / 8
        for i in range(8):
            a = 2 * math.pi * i / 8 + 0.3
            d = 0.45 + 1.0 * math.sin(t * math.pi / 2)
            puff(d * math.cos(a), d * math.sin(a) + 0.25 * t, (0.62 if i % 2 else 0.5) * (1 - 0.65 * t * t),
                 SMOKE if i % 2 else SMOKE_D, (i % 3) * 0.1, i)
        if f < 8:
            puff(0, 0, 0.75 - 0.2 * (f - 5), FIRE_O, -0.6, 2)
    if 2 <= f < 11:
        t = (f - 1) / 10
        for i in range(6):
            a = 2 * math.pi * i / 6 + 0.75
            x, z = 2.0 * t * math.cos(a) * 0.95, 1.9 * t * math.sin(a) - 0.6 * t * t
            r = 0.14 * (1 - 0.5 * t)
            disc_pts([(x - r, z - r * 0.5), (x + r * 0.7, z - r), (x + r, z + r * 0.4), (x - r * 0.3, z + r)],
                     -1.6, IRON_D if i % 2 else FIRE_Y, outline=0.04)


def smoke(f):
    for i, (x0, ph, r) in enumerate(((-0.75, 0.0, 0.66), (0.7, 0.13, 0.72), (-0.1, 0.27, 0.86), (0.15, 0.5, 0.7),
                                     (-0.65, 0.62, 0.76), (0.75, 0.76, 0.62), (0.0, 0.88, 0.8))):
        t = (f / 8 + ph) % 1.0
        k = math.sin(math.pi * (0.08 + 0.92 * t)) ** 0.6
        puff(x0 + 0.18 * math.sin(2 * math.pi * t + i), -1.05 + 2.1 * t, r * k, SMOKE if i % 2 else SMOKE_D,
             -0.12 * i, i)


def coin(f):
    t = f / 8
    z = -0.7 + 1.5 * math.sin(math.pi * t)
    a = math.pi * 2 * t
    before = meshes()
    lathe([(0, -0.14), (0.7, -0.14), (0.78, -0.07), (0.78, 0.07), (0.7, 0.14), (0, 0.14)], (0, 0, 0), GOLD, 0.055)
    o = meshes()[-1]
    o.rotation_euler = (math.radians(90), 0, 0)
    for s in (-1, 1):
        torus((0, s * 0.15, 0), 0.55, 0.05, GOLD, 0.025, rot=(math.radians(90), 0, 0))
        star_shape(0, 0, 0.42, WHITE, y=s * 0.18, n=5, inner=0.45, outline=0.03)
    new = [o for o in meshes() if o not in before]
    bpy.context.view_layer.update()
    mat = Matrix.Translation((0, 0, z)) @ Matrix.Rotation(a, 4, "Z")
    for o in new:
        o.matrix_world = mat @ o.matrix_world
    for i, (x, zz, ph) in enumerate(((-1.1, 0.7, 0.0), (1.15, 0.2, 0.35), (-0.85, -0.8, 0.65), (0.9, 1.2, 0.8))):
        k = math.sin(math.pi * ((t + ph) % 1.0))
        star_shape(x, zz, 0.36 * k, YELLOW, y=-1.0)


def heart_fx(f):
    s = (0.55, 1.2, 0.95, 1.05, 1.0, 0.92)[f]
    z = (-0.45, -0.35, -0.2, 0.05, 0.35, 0.65)[f]
    heart(0, z, s, PINK)
    ball((-0.42 * s, -0.5, z + 0.36 * s), (0.14 * s, 0.06, 0.2 * s), WHITE, 0, rot=(0, 0.7, 0))
    if f:
        for i, (x, zz, r) in enumerate(((-1.25, -0.5, 0.3), (1.2, -0.1, 0.36), (0.9, -1.0, 0.2))):
            heart(x * (0.85 + 0.06 * f), zz + 0.17 * f, r * min(1, f / 2), PINK, -0.2)


def confetti(f):
    rnd = random.Random(42)
    cols = (RED, YELLOW, GREEN, BREW, PURPLE, PINK, BLUE)
    t = f / 11
    for i in range(46):
        x0, vx = rnd.uniform(-1.5, 1.5), rnd.uniform(-0.5, 0.5)
        z0, fall = rnd.uniform(0.3, 2.3), rnd.uniform(2.0, 3.3)
        spin, phase = rnd.uniform(-9, 9), rnd.uniform(0, 6.3)
        w, h = rnd.uniform(0.09, 0.14), rnd.uniform(0.14, 0.24)
        x, z = x0 + vx * t + 0.12 * math.sin(phase + 7 * t), z0 - fall * t
        if not (-1.7 < x < 1.7 and -1.7 < z < 1.7):
            continue
        squash = max(0.25, abs(math.cos(phase + spin * t)))
        o = prism([(-w, -h * squash), (w, -h * squash), (w, h * squash), (-w, h * squash)], 0.05, (x, -0.01 * i, z),
                  cols[i % len(cols)], rot=(0, phase + spin * t * 0.6, 0), outline=0.03, bevel=0)


def sneeze(f):
    if f < 2:  # tarik napas: garis menuju hidung
        for i in range(7):
            a = math.radians(-60 + i * 20)
            r0, r1 = 1.75 - 0.55 * f, 1.05 - 0.5 * f
            tube([(-1.3 + r0 * math.cos(a), 0, r0 * math.sin(a)), (-1.3 + r1 * math.cos(a), 0, r1 * math.sin(a))],
                 0.075, WHITE, 0.035, [0.2, 1.0])
        puff(-1.3, 0, 0.2 + 0.15 * f, FIRE_Y, -0.2, 1)
        return
    k = f - 2  # semburan ke kanan
    L = (2.1, 3.05, 2.65, 2.5)[k]
    if k < 3:
        h = (0.75, 1.15, 0.85)[k]
        x0 = -1.55 + 0.35 * k
        pts = [(x0, 0.0), (x0 + L * 0.55, h * 0.55), (x0 + L * 0.7, h), (x0 + L * 0.8, h * 0.5), (x0 + L, h * 0.35),
               (x0 + L * 0.86, 0), (x0 + L, -h * 0.45), (x0 + L * 0.76, -h * 0.48), (x0 + L * 0.66, -h * 0.95),
               (x0 + L * 0.5, -h * 0.5)]
        disc_pts(pts, 0, FIRE_O, depth=0.2, outline=0.055, bevel=0.06)
        disc_pts([(x0 + 0.15 + (x - x0) * 0.66, z * 0.55) for x, z in pts], -0.25, FIRE_Y, outline=0, bevel=0.03)
        puff(x0 + 0.1, 0, 0.3, FIRE_Y, -0.5, 4)
    else:
        puff(0.7, 0.1, 0.55, SMOKE, 0, 6)
        puff(-0.2, -0.15, 0.35, SMOKE_D, -0.2, 7)
    rnd = random.Random(5)
    for i in range(10):
        a, sp = rnd.uniform(-0.65, 0.65), rnd.uniform(0.75, 1.0)
        d = sp * (1.4 + 0.55 * k)
        x, z = -1.45 + d * math.cos(a), d * math.sin(a) - 0.05 * k * k
        if x < 1.65 and abs(z) < 1.65:
            star_shape(x, z, 0.24 * (1 - 0.18 * k), YELLOW if i % 2 else FIRE_O, rot=20 * i, y=-0.6, outline=0.03)


def transform(f):
    if f < 5:  # pusaran
        for arm, mat in ((0, TOAD), (1, PURPLE), (2, TOAD)):
            pts, tp = [], []
            for i in range(14):
                u = i / 13
                a = arm * 2 * math.pi / 3 + u * 4.2 + f * 1.1
                r = (0.15 + 1.55 * u) * (0.6 + 0.4 * min(1, f / 2)) * (1 if f < 3 else 1 - 0.22 * (f - 2))
                pts.append((r * math.cos(a), 0.4 + 0.1 * arm, r * math.sin(a)))
                tp.append(0.15 + math.sin(math.pi * u * 0.9))
            tube(pts, 0.16 if f < 4 else 0.09, mat, 0.04, tp)
    if 2 <= f < 7:  # asap "puf"
        s = (0.55, 0.95, 1.15, 1.0, 0.7)[f - 2]
        puff(0, 0, 0.95 * s, SMOKE, -0.3, 3)
        for i in range(6):
            a = 2 * math.pi * i / 6 + 0.4
            d = 0.75 + 0.2 * (f - 2)
            puff(d * math.cos(a), d * math.sin(a), 0.42 * s * (1 - 0.12 * (f - 2)), SMOKE if i % 2 else PURPLE, -0.15, i)
    if f >= 4:  # bintang
        k = f - 4
        for i in range(7):
            a = 2 * math.pi * i / 7 + 0.9
            d = 0.6 + 0.33 * k
            star_shape(d * math.cos(a), d * math.sin(a), (0.3, 0.45, 0.4, 0.26)[k] * (1 if i % 2 else 0.75),
                       YELLOW if i % 2 else WHITE, rot=25 * k, y=-1.5, n=5 if i % 2 else 4, inner=0.45 if i % 2 else 0.28)


def fade(alpha):
    def post(a):
        a[..., 3] *= alpha
        return a
    return post


EFFECTS = (
    # nama, jumlah frame, fungsi, alpha per frame (hilang pelan)
    ("fx_splash", 6, splash, (1, 1, 1, 1, .85, .55)),
    ("fx_sparkle", 8, sparkle, (1,) * 8),
    ("fx_explosion", 12, explosion, (1, 1, 1, 1, 1, 1, 1, .95, .85, .7, .5, .3)),
    ("fx_smoke", 8, smoke, (.92,) * 8),
    ("fx_coin", 8, coin, (1,) * 8),
    ("fx_heart", 6, heart_fx, (1, 1, 1, 1, .8, .5)),
    ("fx_confetti", 12, confetti, (1, 1, 1, 1, 1, 1, 1, 1, 1, .9, .7, .45)),
    ("fx_sneeze", 6, sneeze, (1, 1, 1, 1, .95, .65)),
    ("fx_transform", 8, transform, (1, 1, 1, 1, 1, 1, .85, .55)),
)

for name, n, fn, alphas in EFFECTS:
    for f in range(n):
        full = "%s_%02d" % (name, f + 1)
        if wanted(full):
            clear()
            random.seed(7)
            fn(f)
            shoot(full, 256, 256, (-2.0, 2.0, -2.0, 2.0), tilt=0, margin=0.0, post=fade(alphas[f]))
print("SELESAI")
