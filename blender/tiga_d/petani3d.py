"""Petani 3D: model lebur mulus, tulang, dan animasi idle/happy/angry/walk.
blender --background --factory-startup --python petani3d.py -- <folder_model>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dasar import *

OUT = sys.argv[sys.argv.index("--") + 1]
HZ, HA, HB, HC = 2.34, 0.82, 0.74, 0.78  # pusat dan jari-jari kepala
V = Vector

# ---------------------------------------------------------------- tulang
BONES = {  # nama: (pangkal, induk)
    "root": ((0, 0, 0), None),
    "basket": ((-1.08, -0.56, 0.45), None),
    "hips": ((0, 0, 0.45), "root"),
    "chest": ((0, 0, 0.95), "hips"),
    "head": ((0, 0, 1.68), "chest"),
    "hat": ((0, 0.05, 2.90), "head"),
}
for s, n in ((-1, "L"), (1, "R")):
    BONES["upper." + n] = ((s * 0.52, 0.02, 1.42), "chest")
    BONES["fore." + n] = ((s * 0.88, -0.06, 1.02), "upper." + n)
    BONES["hand." + n] = ((s * 0.92, -0.42, 0.90), "fore." + n)
    BONES["eye." + n] = ((s * 0.29, -0.40, HZ + 0.03), "head")
    BONES["arc." + n] = ((s * 0.29, -0.40, HZ + 0.03), "head")
    BONES["brow." + n] = ((s * 0.30, -0.70, HZ + 0.32), "head")
for n in ("idle", "happy", "angry"):
    BONES["mouth_" + n] = ((0, -0.40, HZ - 0.40), "head")

arm_data = bpy.data.armatures.new("rig")
rig = bpy.data.objects.new("rig", arm_data)
sc.collection.objects.link(rig)
active(rig)
bpy.ops.object.mode_set(mode="EDIT")
for name, (head, parent) in BONES.items():
    b = arm_data.edit_bones.new(name)
    b.head, b.tail, b.roll = head, V(head) + V((0, 0, 0.2)), 0
    if parent:
        b.parent = arm_data.edit_bones[parent]
bpy.ops.object.mode_set(mode="OBJECT")

parts = []


def seg_dist(p, a, b):
    ab = b - a
    u = max(0, min(1, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * u)).length


def skin(o, weights):
    """weights: nama tulang (kaku) atau {tulang: (titik_a, titik_b)} untuk campuran halus di sendi."""
    if isinstance(weights, str):
        o.vertex_groups.new(name=weights).add(range(len(o.data.vertices)), 1.0, "REPLACE")
    else:
        groups = {n: o.vertex_groups.new(name=n) for n in weights}
        for v in o.data.vertices:
            w = {n: 1.0 / (seg_dist(v.co, V(a), V(b)) + 0.02) ** 5 for n, (a, b) in weights.items()}
            total = sum(w.values())
            for n, x in w.items():
                if x / total > 0.01:
                    groups[n].add([v.index], x / total, "REPLACE")
    parts.append(o)
    return o


# ---------------------------------------------------------------- badan
def face_y(x, dz, lift=0.0):
    return -HB * math.sqrt(max(0.02, 1 - (x / HA) ** 2 - (dz / HC) ** 2)) - lift


def disc(x, dz, rx, rz, depth, material, lift, bone):
    """Cakram cembung yang menempel mengikuti lengkung wajah."""
    o = ellipsoid((0, 0, 0), (rx, depth, rz), material, 3)
    for v in o.data.vertices:
        px, pz = x + v.co.x, dz + v.co.z
        v.co = V((px, face_y(px, pz, lift) + v.co.y, HZ + pz))
    return skin(o, bone)


def line(pts, r, material, lift, bone, taper=None):
    return skin(tube([(x, face_y(x, dz, lift), HZ + dz) for x, dz in pts], r, material, taper), bone)


# torso: kemeja, celana
skin(fuse(chain([(0, 0, 0.55), (0, 0, 1.05), (0, 0.01, 1.42), (0, 0, 1.62)], [0.66, 0.62, 0.52, 0.22]), "shirt", "shirt",
          faces=3500), {"hips": ((0, 0, 0.3), (0, 0, 0.75)), "chest": ((0, 0, 1.15), (0, 0, 1.6))})
skin(lathe([(0, 0.0), (0.70, 0.0), (0.74, 0.20), (0.72, 0.50), (0.68, 0.70), (0.66, 0.76), (0.60, 0.74), (0, 0.72)], "pants"), "hips")
skin(torus((0, 0, 0.73), 0.665, 0.045, "leather"), "hips")
# celemek dada mengikuti lengkung badan
bm = bmesh.new()
cols, rows = 14, 12
grid = []
for j in range(rows + 1):
    z = 0.68 + 0.62 * j / rows
    r = 0.69 if z < 1.0 else 0.69 - (z - 1.0) * 0.24
    half = 0.44 - 0.09 * j / rows
    grid.append([bm.verts.new((x, -math.sqrt(max(0.05, r * r - x * x)) - 0.035, z))
                 for x in (-half + 2 * half * i / cols for i in range(cols + 1))])
for j in range(rows):
    for i in range(cols):
        bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
bib = obj("bib", bm, "pants")
apply(bib, "SOLIDIFY", thickness=0.05, offset=0)
skin(bib, {"hips": ((0, -0.6, 0.6), (0, -0.6, 0.8)), "chest": ((0, -0.55, 1.1), (0, -0.55, 1.4))})
skin(slab((0.34, 0.05, 0.24), (0, -0.735, 0.92), "leather", 0.02), "hips")
for s in (-1, 1):
    skin(tube([(s * 0.32, -0.66, 1.24), (s * 0.40, -0.52, 1.46), (s * 0.38, -0.16, 1.66), (s * 0.34, 0.30, 1.50)], 0.07, "leather"), "chest")
    skin(ellipsoid((s * 0.31, -0.68, 1.22), (0.08, 0.05, 0.08), "gold"), "chest")
# syal
skin(torus((0, 0, 1.64), 0.29, 0.10, "scarf"), "chest")
bm = bmesh.new()
N = 10
rows = []
for j in range(N + 1):  # bandana segitiga yang melengkung mengikuti dada
    u = j / N
    z, half = 1.60 - 0.42 * u, max(0.012, 0.36 * (1 - u))
    y = -0.60 - 0.19 * min(1.0, u * 1.8)
    rows.append([bm.verts.new((half * (2 * i / N - 1), y + 0.10 * (2 * i / N - 1) ** 2 * (1 - u), z)) for i in range(N + 1)])
for j in range(N):
    for i in range(N):
        bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
bandana = obj("bandana", bm, "scarf")
apply(bandana, "SOLIDIFY", thickness=0.045, offset=0)
skin(bandana, "chest")
# lengan dan tangan: satu permukaan per sisi
for s, n in ((-1, "L"), (1, "R")):
    sh, el, wr = V(BONES["upper." + n][0]), V(BONES["fore." + n][0]), V(BONES["hand." + n][0])
    blend = {"upper." + n: (sh, el), "fore." + n: (el, wr)}
    sleeve = chain([sh - V((s * 0.08, 0, 0)), sh.lerp(el, 0.5), el, el.lerp(wr, 0.12)], [0.24, 0.18, 0.165, 0.15])
    skin(fuse(sleeve, "sleeve", "shirt", faces=1600), blend)
    cuff_dir = (wr - el).normalized()
    cuff = torus((0, 0, 0), 0.135, 0.05, "shirt_dark", seg=32)
    cuff.data.transform(Matrix.Translation(el + cuff_dir * 0.07) @ cuff_dir.to_track_quat("Z", "Y").to_matrix().to_4x4())
    skin(cuff, "fore." + n)
    skin(fuse(chain([el + cuff_dir * 0.05, wr], [0.115, 0.085]), "forearm", "skin", 0.022, 4, 900), blend)
    p = wr + V((s * 0.03, -0.05, -0.04))
    hand = [ellipsoid(p, (0.145, 0.12, 0.15))]
    for dx, dy, dz in ((-0.075, -0.10, -0.15), (0.015, -0.11, -0.18), (0.10, -0.09, -0.14)):
        tip = p + V((s * dx * 1.25, dy, dz))
        hand += chain([p + V((s * dx * 0.6, -0.03, -0.05)), tip], [0.062, 0.048])
    hand += chain([p + V((-s * 0.09, -0.06, 0.04)), p + V((-s * 0.17, -0.15, -0.03))], [0.065, 0.048])
    skin(fuse(hand, "hand", "skin", 0.016, 3, 1400), "hand." + n)

# keranjang jamur di tangan kiri
c = V((-1.14, -0.56, 0.52))
skin(lathe([(0, -0.24), (0.22, -0.23), (0.30, -0.06), (0.33, 0.08), (0.29, 0.09), (0, 0.04)], "wicker", 32, c), "basket")
for z, r in ((-0.13, 0.275), (-0.02, 0.32), (0.09, 0.33)):
    skin(torus((c.x, c.y, c.z + z), r, 0.025, "cork", seg=40), "basket")
skin(tube([c + V((-0.29, 0, 0.1)), c + V((0, 0, 0.40)), c + V((0.29, 0, 0.1))], 0.035, "cork"), "basket")
for dx, dy, r in ((-0.12, -0.03, 0.14), (0.13, -0.05, 0.115)):
    skin(lathe([(0, 0), (0.05, 0), (0.042, 0.12), (0, 0.13)], "cream", 20, c + V((dx, dy, 0.03))), "basket")
    skin(lathe([(0, r * 0.8), (r * 0.55, r * 0.66), (r * 0.94, r * 0.25), (r, 0.0), (r * 0.7, -0.015), (0, 0)], "red", 28,
               c + V((dx, dy, 0.14))), "basket")

# ---------------------------------------------------------------- kepala
head_parts = [ellipsoid((0, 0, HZ), (HA, HB, HC), sub=4), ellipsoid((0, -0.10, HZ - 0.30), (0.62, 0.60, 0.46))]
for s in (-1, 1):
    head_parts.append(ellipsoid((s * 0.80, 0.02, HZ - 0.08), (0.15, 0.09, 0.19)))
skin(fuse(head_parts, "head", "skin", 0.03, 5, 6000), "head")
skin(ellipsoid((0, face_y(0, -0.15, 0.04), HZ - 0.15), (0.11, 0.11, 0.095), "skin"), "head")
for s in (-1, 1):
    skin(ellipsoid((s * 0.86, -0.07, HZ - 0.08), (0.06, 0.035, 0.10), "blush"), "head")
    disc(s * 0.50, -0.21, 0.13, 0.075, 0.016, "blush", 0.0, "head")
    for dx, dz in ((0.42, -0.10), (0.50, -0.07), (0.57, -0.12)):
        disc(s * dx, dz, 0.014, 0.014, 0.006, "freckle", 0.012, "head")

# rambut: satu massa dengan ujung-ujung runcing
hair = []
for x, y, z, rx, ry, rz in ((0, 0.14, 0.22, 0.90, 0.74, 0.70), (0, 0.30, -0.08, 0.76, 0.56, 0.62)):
    hair.append(ellipsoid((x, y, HZ + z), (rx, ry, rz), sub=3))
# potong bagian depan supaya wajah terbuka
for o in hair:
    for v in o.data.vertices:
        limit = face_y(v.co.x, min(v.co.z - HZ, 0.5), -0.20)
        if v.co.z < HZ + 0.52 and v.co.y < limit:
            v.co.y = limit
for s in (-1, 1):
    hair += chain([(s * 0.74, -0.14, HZ + 0.34), (s * 0.82, -0.24, HZ + 0.04), (s * 0.73, -0.30, HZ - 0.16)], [0.17, 0.13, 0.03])
    hair += chain([(s * 0.66, 0.34, HZ - 0.20), (s * 0.82, 0.22, HZ - 0.50)], [0.18, 0.04])
for x0, x1, r, drop in ((-0.62, -0.44, 0.17, 0.33), (-0.34, -0.12, 0.19, 0.38), (0.0, 0.18, 0.19, 0.34),
                        (0.34, 0.46, 0.17, 0.37), (0.60, 0.66, 0.14, 0.30)):
    hair += chain([(x0, face_y(x0, 0.52) + 0.10, HZ + 0.64),
                   ((x0 + x1) / 2, face_y((x0 + x1) / 2, 0.50, 0.06), HZ + 0.52),
                   (x1, face_y(x1, drop, 0.03), HZ + drop + 0.06)], [r, r * 0.62, 0.028])
skin(fuse(hair, "hair", "hair", 0.026, 3, 6000), "head")

# mata, alis, mulut
for s, n in ((-1, "L"), (1, "R")):
    ex, ez, eye = s * 0.29, 0.02, "eye." + n
    disc(ex, ez, 0.165, 0.205, 0.050, "eye_white", 0.0, eye)
    disc(ex - s * 0.015, ez - 0.015, 0.108, 0.140, 0.028, "iris", 0.048, eye)
    disc(ex - s * 0.020, ez - 0.020, 0.062, 0.085, 0.018, "pupil", 0.072, eye)
    disc(ex - 0.048, ez + 0.055, 0.038, 0.042, 0.012, "shine", 0.094, eye)
    disc(ex + 0.028, ez - 0.075, 0.018, 0.018, 0.008, "shine", 0.094, eye)
    line([(ex - 0.17, ez + 0.11), (ex - 0.06, ez + 0.215), (ex + 0.08, ez + 0.212), (ex + 0.175, ez + 0.10)], 0.026, "pupil",
         0.055, eye, [0.45, 1.1, 1.1, 0.45])
    line([(ex - 0.15, ez - 0.04), (ex, ez + 0.10), (ex + 0.15, ez - 0.04)], 0.042, "pupil", 0.04, "arc." + n, [0.45, 1.15, 0.45])
    line([(ex - 0.16, 0.30), (ex, 0.37), (ex + 0.16, 0.30)], 0.048, "hair_dark", 0.085, "brow." + n, [0.55, 1.0, 0.55])
line([(-0.21, -0.36), (-0.02, -0.45), (0.21, -0.34)], 0.032, "mouth", 0.03, "mouth_idle", [0.5, 1.2, 0.5])
line([(0.12, -0.41), (0.42, -0.45), (0.70, -0.36)], 0.020, "straw", 0.16, "mouth_idle")
for dx, dz in ((0.13, 0.07), (0.16, 0.0), (0.10, 0.12)):
    y = face_y(0.70, -0.36, 0.16)
    skin(tube([(0.68, y, HZ - 0.36), (0.70 + dx, y - 0.02, HZ - 0.36 + dz)], 0.028, "straw_dark", [1.0, 0.1]), "mouth_idle")
# mulut tertawa: bentuk D terisi
bm = bmesh.new()
pts = [(-0.25, -0.33), (-0.12, -0.345), (0.0, -0.35), (0.12, -0.345), (0.25, -0.33), (0.20, -0.45), (0.11, -0.53), (0.0, -0.555),
       (-0.11, -0.53), (-0.20, -0.45)]
bm.faces.new([bm.verts.new((x, face_y(x, z, 0.025), HZ + z)) for x, z in pts])
grin = obj("grin", bm, "mouth", False)
apply(grin, "SOLIDIFY", thickness=0.035, offset=0)
skin(grin, "mouth_happy")
line([(-0.21, -0.355), (0.0, -0.375), (0.21, -0.355)], 0.026, "eye_white", 0.05, "mouth_happy", [0.4, 1.0, 0.4])
disc(0.01, -0.495, 0.11, 0.04, 0.018, "tongue", 0.045, "mouth_happy")
line([(-0.20, -0.50), (-0.08, -0.40), (0.08, -0.40), (0.20, -0.50)], 0.045, "mouth", 0.035, "mouth_angry", [0.5, 1.2, 1.2, 0.5])

# ---------------------------------------------------------------- topi jerami
hat_parts = [
    lathe([(0, 0.0), (0.76, 0.01), (1.02, -0.035), (1.22, -0.05), (1.34, 0.03), (1.30, 0.07), (1.05, 0.04), (0.76, 0.10), (0, 0.09)], "straw", 72),
    lathe([(0.76, 0.06), (0.71, 0.34), (0.62, 0.52), (0.42, 0.63), (0.18, 0.66), (0, 0.655)], "straw", 56),
    lathe([(0.772, 0.10), (0.755, 0.20), (0.728, 0.29), (0.69, 0.28)], "scarf", 56),
]
for r, z in ((0.90, 0.066), (1.07, 0.040), (1.20, 0.047)):
    hat_parts.append(torus((0, 0, z), r, 0.011, "straw_dark", seg=56))
for r, z in ((0.665, 0.455), (0.50, 0.59)):
    hat_parts.append(torus((0, 0, z), r, 0.011, "straw_dark", seg=48))
for i in range(34):
    a = 6.2832 * i / 34 + random.uniform(-0.07, 0.07)
    r1 = random.uniform(1.41, 1.50)
    hat_parts.append(tube([(1.27 * math.cos(a), 1.27 * math.sin(a), 0.02), (r1 * math.cos(a), r1 * math.sin(a), random.uniform(-0.04, 0.07))],
                          0.022, "straw" if i % 3 else "straw_dark", [1.0, 0.15], 1))
hm = Matrix.Translation((0, 0.12, HZ + 0.54)) @ Matrix.Rotation(math.radians(-4), 4, "Y") @ Matrix.Rotation(math.radians(-16), 4, "X") @ Matrix.Scale(0.95, 4)
for o in hat_parts:
    o.data.transform(hm)
    skin(o, "hat")

# ---------------------------------------------------------------- gabung
body = join(parts, "Farmer")
body.parent = rig
body.modifiers.new("rig", "ARMATURE").object = rig


# ---------------------------------------------------------------- animasi
def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def keys(t, table):
    """Nilai halus dari daftar (waktu, nilai)."""
    if t <= table[0][0]:
        return table[0][1]
    for (t0, v0), (t1, v1) in zip(table, table[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * ease((t - t0) / (t1 - t0))
    return table[-1][1]


def pose(name, t, length):
    """Sumbu dunia: x kanan, y menjauh, z atas. rot = (angguk, putar, miring)."""
    p = {b: [[0, 0, 0], [0, 0, 0], [1, 1, 1]] for b in BONES}  # geser, rotasi, skala (dunia)
    w = 6.2832 * t / length
    mood = {"idle": "idle", "walk": "idle", "happy": "happy", "angry": "angry"}[name]
    for m in ("idle", "happy", "angry"):
        if m != mood:
            p["mouth_" + m][2] = [0.001] * 3
    for n in "LR":
        p[("arc." if mood != "happy" else "eye.") + n][2] = [0.001] * 3

    if name in ("idle", "walk"):
        blink = keys(t, [(0, 1), (length * 0.70, 1), (length * 0.73, 0.08), (length * 0.77, 1), (length, 1)])
        for n in "LR":
            p["eye." + n][2] = [1, 1, blink]
    if name == "idle":
        breath = math.sin(w)
        p["chest"][0][2] = 0.022 * breath
        p["chest"][2] = [1 + 0.014 * breath, 1 + 0.02 * breath, 1]
        p["head"][1] = [0.025 * math.sin(w - 0.7), 0.05 * math.sin(w * 0.5), 0.045 * math.sin(w)]
        p["head"][0][2] = 0.012 * math.sin(w - 0.5)
        p["hat"][1][2] = 0.022 * math.sin(w - 1.3)
        for s, n in ((-1, "L"), (1, "R")):
            p["upper." + n][1] = [0.035 * math.sin(w - 0.4), 0, s * 0.035 * math.sin(w)]
            p["hand." + n][1][0] = 0.06 * math.sin(w - 1.2)
            p["brow." + n][0][2] = 0.012 * math.sin(w - 0.9)
    elif name == "walk":
        step = abs(math.sin(w))
        p["root"][0][2] = 0.13 * step
        p["root"][1][2] = 0.055 * math.sin(w)
        sq = 0.05 * (0.5 - step)
        p["root"][2] = [1 + sq, 1 + sq, 1 - sq]
        p["head"][1] = [0.04 * math.sin(2 * w - 0.8), 0, -0.05 * math.sin(w - 0.5)]
        p["hat"][0][2] = 0.05 * abs(math.sin(w - 0.6))
        for s, n in ((-1, "L"), (1, "R")):
            p["upper." + n][1][0] = s * 0.35 * math.sin(w)
            p["fore." + n][1][0] = -0.15 - 0.1 * math.sin(2 * w)
    elif name == "happy":
        u = t / length
        height = keys(u, [(0, 0), (0.12, 0), (0.38, 0.55), (0.58, 0), (1, 0)])
        sq = keys(u, [(0, 0), (0.12, -0.13), (0.24, 0.11), (0.45, 0.02), (0.58, -0.12), (0.72, 0.05), (0.86, -0.015), (1, 0)])
        up = keys(u, [(0, 0), (0.10, -0.12), (0.32, 1.0), (0.42, 0.93), (0.75, 1.0), (1, 0.95)])
        p["root"][0][2] = height
        p["root"][2] = [1 - sq * 0.6, 1 - sq * 0.6, 1 + sq]
        p["head"][1] = [-0.14 * up, 0, 0.09 * math.sin(u * 12.566) * up]
        p["hat"][0][2] = keys(u, [(0, 0), (0.24, -0.03), (0.45, 0.20), (0.66, -0.02), (0.80, 0.04), (1, 0)])
        for s, n in ((-1, "L"), (1, "R")):
            wave = math.sin(u * 31.4) * 0.14 * keys(u, [(0.3, 0), (0.45, 1), (0.9, 1), (1, 0.3)])
            p["upper." + n][1] = [-0.3 * up, 0, s * (1.45 * up)]
            p["fore." + n][1] = [-0.2 * up, 0, s * (0.55 * up + wave)]
            p["hand." + n][1] = [-0.3 * up, 0, s * (0.35 * up + wave)]
            p["brow." + n][0][2] = 0.05 * up
    elif name == "angry":
        shake = math.sin(w * 6)
        pulse = 0.5 + 0.5 * math.sin(w * 2)
        p["root"][0][0] = 0.022 * shake
        p["chest"][1][0] = 0.13 + 0.03 * pulse
        p["head"][1] = [0.10, 0, 0.035 * math.sin(w * 3)]
        p["head"][0][2] = -0.05
        p["hat"][0][2] = 0.035 * abs(math.sin(w * 3))
        for s, n in ((-1, "L"), (1, "R")):
            p["upper." + n][1] = [-0.55 - 0.08 * pulse, 0, s * 0.35]
            p["fore." + n][1] = [-1.05, 0, -s * 0.25]
            p["hand." + n][1] = [-0.2 + 0.12 * shake, 0, 0]
            p["brow." + n][1][2] = s * 0.42
            p["brow." + n][0][2] = -0.055
            p["eye." + n][2] = [1, 1, 0.72]
    return p


rig.animation_data_create()
FPS = 30
sc.render.fps = FPS
for name, length in (("idle", 3.2), ("walk", 0.8), ("happy", 1.3), ("angry", 1.6)):
    action = bpy.data.actions.new(name)
    rig.animation_data.action = action
    frames = int(round(length * FPS))
    for f in range(frames + 1):
        p = pose(name, f / FPS, length)
        for bone, (loc, rot, scl) in p.items():
            pb = rig.pose.bones[bone]
            pb.rotation_mode = "XYZ"
            # tulang mengarah ke atas: lokal X = dunia X, lokal Y = dunia Z, lokal Z = dunia -Y
            # rot diisi: (putar sumbu X, putar sumbu Z, putar lokal Z)
            pb.location = (loc[0], loc[2], -loc[1])
            pb.rotation_euler = (rot[0], rot[1], rot[2])
            pb.scale = (scl[0], scl[2], scl[1])
            for path in ("location", "rotation_euler", "scale"):
                pb.keyframe_insert(path, frame=f)
    rig.animation_data.action = None
    track = rig.animation_data.nla_tracks.new()
    track.name = name
    track.strips.new(name, 0, action)
    track.mute = True

for pb in rig.pose.bones:
    pb.location, pb.rotation_euler, pb.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
for track in rig.animation_data.nla_tracks:
    track.mute = False
export(os.path.join(OUT, "farmer.glb"), animated=True)
print("SELESAI poligon", len(body.data.polygons))
