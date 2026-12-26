"""Sepuluh pelanggan 3D dari satu kerangka: badan lebur, tulang, animasi idle/walk/happy/angry.
blender --background --factory-startup --python tokoh.py -- <folder_model> [id ...]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dasar import *

args = sys.argv[sys.argv.index("--") + 1:]
OUT, ONLY = args[0], args[1:]
HZ, HA, HB, HC = 2.34, 0.82, 0.74, 0.78
V = Vector

SPEC = {
    "farmer": dict(skin="skin", top="shirt", bottom="pants", hair="hair"),
    "knight": dict(skin="skin", top="cAEB6CC", bottom="c6E7590", hair=None),
    "witch": dict(skin="cE8B79A", top="c6C4BB8", bottom="c523A92", hair="cC9C4DA", iris="c5E9A55"),
    "goblin": dict(skin="c8FB85A", top="c8A5A3B", bottom="c5E4535", hair="c3E5A3A", iris="cE9C46A"),
    "granny": dict(skin="skin", top="cC98AB0", bottom="c8E5C84", hair="cDAD6E6"),
    "dragon": dict(skin="c4FC0A8", top="c4FC0A8", bottom="c3E9C8E", hair=None, iris="cF2A23A", flat=True),
    "pirate": dict(skin="cD99A74", top="cA8324C", bottom="c3A3050", hair="c4A2E28"),
    "robot": dict(skin="cC08A54", top="cB5784A", bottom="c7A5038", hair=None, iris="c5AF0E0", robot=True),
    "ghost": dict(skin="cDCE9FF", top="cDCE9FF", bottom="cDCE9FF", hair=None, iris="c4A5A9A", ghost=True),
    "princess": dict(skin="cF7C9AC", top="c7F8FE0", bottom="c5A66B8", hair="cEDE8FF", iris="c6A5AC8"),
}


def build(who):
    global rig, parts, BONES, HB
    spec = SPEC[who]
    SKIN, TOP, BOT = spec["skin"], spec["top"], spec["bottom"]
    HAIR = spec["hair"] or "hair"
    IRIS = spec.get("iris", "iris")
    robot, ghost = spec.get("robot", False), spec.get("ghost", False)
    for o in list(sc.collection.objects):
        bpy.data.objects.remove(o)
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    random.seed(sum(map(ord, who)))
    BONES = {"root": ((0, 0, 0), None), "basket": ((-1.08, -0.56, 0.45), None), "hips": ((0, 0, 0.45), "root"),
             "chest": ((0, 0, 0.95), "hips"), "head": ((0, 0, 1.68), "chest"), "hat": ((0, 0.05, 2.90), "head")}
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

    # ---- badan
    if ghost:
        skin(fuse(chain([(0.42, 0.1, -0.05), (0.10, 0, 0.35), (0, 0, 0.90), (0, 0.01, 1.40), (0, 0, 1.62)], [0.04, 0.34, 0.60, 0.50, 0.22]),
                  "body", SKIN, faces=2600), {"hips": ((0, 0, 0.2), (0, 0, 0.75)), "chest": ((0, 0, 1.15), (0, 0, 1.6))})
    elif robot:
        skin(slab((1.20, 0.90, 0.95), (0, 0, 1.12), TOP, 0.18), "chest")
        skin(slab((1.00, 0.78, 0.55), (0, 0, 0.38), BOT, 0.14), "hips")
        skin(torus((0, 0, 0.66), 0.34, 0.09, "c8C87A8"), "hips")
        skin(torus((0, 0, 1.68), 0.24, 0.08, "c8C87A8"), "chest")
        skin(slab((0.62, 0.05, 0.42), (0, -0.47, 1.20), "c2B2857", 0.04), "chest")
        for i, c in enumerate(("red", "gold", "green")):
            skin(ellipsoid((-0.17 + 0.17 * i, -0.52, 1.28), (0.06, 0.05, 0.06), c), "chest")
        skin(slab((0.40, 0.05, 0.05), (0, -0.51, 1.09), "c5AF0E0", 0.015), "chest")
        for s in (-1, 1):
            for z in (0.78, 1.48):
                skin(ellipsoid((s * 0.46, -0.45, z), (0.055, 0.04, 0.055), "gold"), "chest")
    else:
        skin(fuse(chain([(0, 0, 0.55), (0, 0, 1.05), (0, 0.01, 1.42), (0, 0, 1.62)], [0.66, 0.62, 0.52, 0.22]), "top", TOP, faces=2400),
             {"hips": ((0, 0, 0.3), (0, 0, 0.75)), "chest": ((0, 0, 1.15), (0, 0, 1.6))})
        skin(lathe([(0, 0.0), (0.70, 0.0), (0.74, 0.20), (0.72, 0.50), (0.68, 0.70), (0.66, 0.76), (0.60, 0.74), (0, 0.72)], BOT, 40), "hips")
        skin(torus((0, 0, 0.73), 0.665, 0.045, "leather"), "hips")

    # ---- lengan dan tangan
    for s, n in ((-1, "L"), (1, "R")):
        sh, el, wr = V(BONES["upper." + n][0]), V(BONES["fore." + n][0]), V(BONES["hand." + n][0])
        blend = {"upper." + n: (sh, el), "fore." + n: (el, wr)}
        cuff_dir = (wr - el).normalized()
        if robot:
            skin(tube([sh, el], 0.10, "c8C87A8"), "upper." + n)
            skin(tube([el, wr], 0.085, "c8C87A8"), "fore." + n)
            for pos, bone in ((sh, "upper." + n), (el, "fore." + n)):
                skin(ellipsoid(pos, (0.17, 0.17, 0.17), TOP), bone)
        else:
            sleeve = chain([sh - V((s * 0.08, 0, 0)), sh.lerp(el, 0.5), el, el.lerp(wr, 0.12)], [0.24, 0.18, 0.165, 0.15])
            skin(fuse(sleeve, "sleeve", TOP, faces=1000), blend)
            if not ghost:
                cuff = torus((0, 0, 0), 0.135, 0.05, BOT, seg=24)
                cuff.data.transform(Matrix.Translation(el + cuff_dir * 0.07) @ cuff_dir.to_track_quat("Z", "Y").to_matrix().to_4x4())
                skin(cuff, "fore." + n)
            skin(fuse(chain([el + cuff_dir * 0.05, wr], [0.115, 0.085]), "forearm", SKIN, 0.024, 4, 600), blend)
        p = wr + V((s * 0.03, -0.05, -0.04))
        hand = [ellipsoid(p, (0.145, 0.12, 0.15))]
        for dx, dy, dz in ((-0.075, -0.10, -0.15), (0.015, -0.11, -0.18), (0.10, -0.09, -0.14)):
            hand += chain([p + V((s * dx * 0.6, -0.03, -0.05)), p + V((s * dx * 1.25, dy, dz))], [0.062, 0.048])
        hand += chain([p + V((-s * 0.09, -0.06, 0.04)), p + V((-s * 0.17, -0.15, -0.03))], [0.065, 0.048])
        skin(fuse(hand, "hand", SKIN, 0.018, 3, 900), "hand." + n)

    # ---- kepala
    if robot:
        skin(slab((1.62, 1.36, 1.36), (0, 0, HZ - 0.02), SKIN, 0.30), "head")
        skin(slab((1.30, 0.06, 0.96), (0, -0.69, HZ - 0.10), "c2B2857", 0.03), "head")
        for s in (-1, 1):
            skin(lathe([(0, -0.09), (0.19, -0.08), (0.19, 0.08), (0, 0.09)], "c8C87A8", 20, (0, 0, 0)), "head")
            o = parts[-1]
            o.data.transform(Matrix.Translation((s * 0.86, 0, HZ - 0.05)) @ Matrix.Rotation(math.radians(90), 4, "Y"))
    else:
        head_parts = [ellipsoid((0, 0, HZ), (HA, HB, HC), sub=4), ellipsoid((0, -0.10, HZ - 0.30), (0.62, 0.60, 0.46))]
        if who != "dragon" and not ghost:
            for s in (-1, 1):
                head_parts.append(ellipsoid((s * 0.80, 0.02, HZ - 0.08), (0.15, 0.09, 0.19)))
        if who == "dragon":
            head_parts.append(ellipsoid((0, -0.60, HZ - 0.34), (0.50, 0.55, 0.34)))
        skin(fuse(head_parts, "head", SKIN, 0.032, 5, 3600), "head")
        if who not in ("dragon", "witch", "ghost"):
            skin(ellipsoid((0, face_y(0, -0.15, 0.04), HZ - 0.15), (0.11, 0.11, 0.095), SKIN), "head")
        if who not in ("dragon", "ghost"):
            for s in (-1, 1):
                skin(ellipsoid((s * 0.86, -0.07, HZ - 0.08), (0.06, 0.035, 0.10), "blush"), "head")
        for s in (-1, 1):
            disc(s * 0.52, -0.21, 0.12, 0.07, 0.016, "blush", 0.0, "head")

    # ---- mata, alis, mulut
    lift = 0.42 if who == "dragon" else 0.0
    # mata, alis, mulut
    ALIS = "hair_dark" if who == "farmer" else ("pupil" if robot or ghost or who == "dragon" else HAIR)
    for s, n in ((-1, "L"), (1, "R")):
        ex, ez, eye = s * 0.29, 0.02, "eye." + n
        disc(ex, ez, 0.165, 0.205, 0.050, "eye_white", 0.0, eye)
        disc(ex - s * 0.015, ez - 0.015, 0.108, 0.140, 0.028, IRIS, 0.048, eye)
        disc(ex - s * 0.020, ez - 0.020, 0.062, 0.085, 0.018, "pupil", 0.072, eye)
        disc(ex - 0.048, ez + 0.055, 0.038, 0.042, 0.012, "shine", 0.094, eye)
        disc(ex + 0.028, ez - 0.075, 0.018, 0.018, 0.008, "shine", 0.094, eye)
        line([(ex - 0.17, ez + 0.11), (ex - 0.06, ez + 0.215), (ex + 0.08, ez + 0.212), (ex + 0.175, ez + 0.10)], 0.026, "pupil",
             0.055, eye, [0.45, 1.1, 1.1, 0.45])
        line([(ex - 0.15, ez - 0.04), (ex, ez + 0.10), (ex + 0.15, ez - 0.04)], 0.042, "pupil", 0.04, "arc." + n, [0.45, 1.15, 0.45])
        line([(ex - 0.16, 0.30), (ex, 0.37), (ex + 0.16, 0.30)], 0.048, ALIS, 0.085, "brow." + n, [0.55, 1.0, 0.55])
    line([(-0.21, -0.36), (-0.02, -0.45), (0.21, -0.34)], 0.032, "mouth", 0.03 + lift, "mouth_idle", [0.5, 1.2, 0.5])
    line([(-0.20, -0.50), (-0.08, -0.40), (0.08, -0.40), (0.20, -0.50)], 0.045, "mouth", 0.035 + lift, "mouth_angry", [0.5, 1.2, 1.2, 0.5])

    # mulut tertawa: bentuk D terisi
    bm = bmesh.new()
    pts = [(-0.25, -0.33), (-0.12, -0.345), (0.0, -0.35), (0.12, -0.345), (0.25, -0.33), (0.20, -0.45), (0.11, -0.53), (0.0, -0.555),
           (-0.11, -0.53), (-0.20, -0.45)]
    bm.faces.new([bm.verts.new((x, face_y(x, z, 0.025 + lift), HZ + z)) for x, z in pts])
    grin = obj("grin", bm, "mouth", False)
    apply(grin, "SOLIDIFY", thickness=0.035, offset=0)
    skin(grin, "mouth_happy")
    line([(-0.21, -0.355), (0.0, -0.375), (0.21, -0.355)], 0.026, "eye_white", 0.05 + lift, "mouth_happy", [0.4, 1.0, 0.4])
    disc(0.01, -0.495, 0.11, 0.04, 0.018, "tongue", 0.045 + lift, "mouth_happy")

    # ---- kostum
    WHO[who](SKIN, TOP, BOT, HAIR)

    body = join(parts, "Body")
    body.parent = rig
    body.modifiers.new("rig", "ARMATURE").object = rig
    rig.animation_data_create()
    FPS = 30
    sc.render.fps = FPS
    for name, length in (("idle", 3.2), ("walk", 0.8), ("happy", 1.3), ("angry", 1.6)):
        action = bpy.data.actions.new(name)
        rig.animation_data.action = action
        for f in range(int(round(length * FPS)) + 1):
            p = pose(name, f / FPS, length)
            if ghost:  # melayang
                p["root"][0][2] += 0.16 + 0.10 * math.sin(6.2832 * f / FPS / length)
            for bone, (loc, rot, scl) in p.items():
                pb = rig.pose.bones[bone]
                pb.rotation_mode = "XYZ"
                pb.location = (loc[0], loc[2], -loc[1])
                pb.rotation_euler = rot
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
    export(os.path.join(OUT, "customer_%s.glb" % who), animated=True)
    print("SELESAI", who, len(body.data.polygons))


# ---------------------------------------------------------------- pembantu
def seg_dist(p, a, b):
    ab = b - a
    u = max(0, min(1, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * u)).length


def skin(o, weights):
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


ROBOT_FACE = [False]


def face_y(x, dz, lift=0.0):
    if ROBOT_FACE[0]:
        return -0.72 - lift
    return -HB * math.sqrt(max(0.02, 1 - (x / HA) ** 2 - (dz / HC) ** 2)) - lift


def disc(x, dz, rx, rz, depth, material, lift, bone):
    o = ellipsoid((0, 0, 0), (rx, depth, rz), material, 2)
    for v in o.data.vertices:
        px, pz = x + v.co.x, dz + v.co.z
        v.co = V((px, face_y(px, pz, lift) + v.co.y, HZ + pz))
    return skin(o, bone)


def line(pts, r, material, lift, bone, taper=None):
    return skin(tube([(x, face_y(x, dz, lift), HZ + dz) for x, dz in pts], r, material, taper), bone)


def cap_hair(HAIR, locks=True, back=0.0):
    hair = []
    for x, y, z, rx, ry, rz in ((0, 0.14, 0.22, 0.90, 0.74, 0.70), (0, 0.30, -0.08, 0.76, 0.56, 0.62 + back)):
        hair.append(ellipsoid((x, y, HZ + z - back * 0.5), (rx, ry, rz), sub=3))
    for o in hair:
        for v in o.data.vertices:
            limit = face_y(v.co.x, min(v.co.z - HZ, 0.5), -0.20)
            if v.co.z < HZ + 0.52 and v.co.y < limit:
                v.co.y = limit
    if locks:
        for x0, x1, r, drop in ((-0.62, -0.44, 0.17, 0.36), (-0.34, -0.12, 0.19, 0.40), (0.0, 0.18, 0.19, 0.37),
                                (0.34, 0.46, 0.17, 0.39), (0.60, 0.66, 0.14, 0.33)):
            hair += chain([(x0, face_y(x0, 0.52) + 0.10, HZ + 0.64), ((x0 + x1) / 2, face_y((x0 + x1) / 2, 0.50, 0.06), HZ + 0.54),
                           (x1, face_y(x1, drop, 0.03), HZ + drop + 0.06)], [r, r * 0.62, 0.028])
    skin(fuse(hair, "hair", HAIR, 0.03, 3, 3000), "head")


def cone_hat(mat, band, bend=0.55, brim=1.12):
    skin(lathe([(0, 0.0), (brim, -0.03), (brim + 0.05, 0.04), (0.70, 0.10), (0, 0.11)], mat, 48, (0, 0.08, HZ + 0.56)), "hat")
    skin(tube([(0, 0.08, HZ + 0.58), (0.02, 0.08, HZ + 1.05), (0.12, 0.10, HZ + 1.45), (bend, 0.14, HZ + 1.62)], 0.64, mat,
              [1.0, 0.62, 0.34, 0.03], 6), "hat")
    skin(torus((0, 0.08, HZ + 0.72), 0.57, 0.065, band), "hat")


# ---------------------------------------------------------------- kostum
def farmer(SKIN, TOP, BOT, HAIR):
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
    skin(slab((0.34, 0.05, 0.24), (0, -0.735, 0.92), "leather", 0.02), "hips")
    for s in (-1, 1):
        skin(tube([(s * 0.32, -0.66, 1.24), (s * 0.40, -0.52, 1.46), (s * 0.38, -0.16, 1.66), (s * 0.34, 0.30, 1.50)], 0.07, "leather"), "chest")
        skin(ellipsoid((s * 0.31, -0.68, 1.22), (0.08, 0.05, 0.08), "gold"), "chest")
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
    line([(0.12, -0.41), (0.42, -0.45), (0.70, -0.36)], 0.020, "straw", 0.16, "mouth_idle")
    for dx, dz in ((0.13, 0.07), (0.16, 0.0), (0.10, 0.12)):
        y = face_y(0.70, -0.36, 0.16)
        skin(tube([(0.68, y, HZ - 0.36), (0.70 + dx, y - 0.02, HZ - 0.36 + dz)], 0.028, "straw_dark", [1.0, 0.1]), "mouth_idle")
    hat_parts = [
        lathe([(0, 0.0), (0.76, 0.01), (1.02, -0.035), (1.22, -0.05), (1.34, 0.03), (1.30, 0.07), (1.05, 0.04), (0.76, 0.10), (0, 0.09)], "straw", 72),
        lathe([(0.76, 0.06), (0.71, 0.34), (0.62, 0.52), (0.42, 0.63), (0.18, 0.66), (0, 0.655)], "straw", 56),
        lathe([(0.772, 0.10), (0.755, 0.20), (0.728, 0.29), (0.69, 0.28)], "scarf", 56),
    ]
    for r, z in ((0.90, 0.066), (1.07, 0.040), (1.20, 0.047)):
        hat_parts.append(torus((0, 0, z), r, 0.011, "straw_dark", seg=56))
    for r, z in ((0.665, 0.455), (0.50, 0.59)):
        hat_parts.append(torus((0, 0, z), r, 0.011, "straw_dark", seg=48))
    for i in range(26):
        a = 6.2832 * i / 26 + random.uniform(-0.07, 0.07)
        r1 = random.uniform(1.41, 1.50)
        hat_parts.append(tube([(1.27 * math.cos(a), 1.27 * math.sin(a), 0.02), (r1 * math.cos(a), r1 * math.sin(a), random.uniform(-0.04, 0.07))],
                              0.022, "straw" if i % 3 else "straw_dark", [1.0, 0.15], 1))
    hm = Matrix.Translation((0, 0.12, HZ + 0.54)) @ Matrix.Rotation(math.radians(-4), 4, "Y") @ Matrix.Rotation(math.radians(-16), 4, "X") @ Matrix.Scale(0.95, 4)
    for o in hat_parts:
        o.data.transform(hm)
        skin(o, "hat")


def shoulder_cape(mat, z=1.45, r=0.74):
    skin(lathe([(r, z - 0.28), (r - 0.04, z - 0.05), (0.46, z + 0.18), (0.24, z + 0.26)], mat, 40), "chest")


def knight(SKIN, TOP, BOT, HAIR):
    steel, dark = "cAEB6CC", "c6E7590"
    dome = lathe([(0.90, -0.05), (0.89, 0.30), (0.74, 0.62), (0.44, 0.80), (0, 0.86)], steel, 48, (0, 0.04, HZ + 0.22))
    for v in dome.data.vertices:
        if v.co.y < -0.3 and v.co.z < HZ + 0.50:
            v.co.z = HZ + 0.50
    skin(dome, "head")
    skin(torus((0, 0.04, HZ + 0.50), 0.86, 0.055, "gold"), "head")
    for s in (-1, 1):
        skin(fuse(chain([(s * 0.80, -0.10, HZ + 0.30), (s * 0.80, -0.22, HZ - 0.28)], [0.20, 0.11]), "cheek", steel, 0.028, 4, 500), "head")
        skin(ellipsoid((s * 0.86, -0.20, HZ + 0.34), (0.08, 0.08, 0.08), "gold"), "head")
        skin(fuse([ellipsoid((s * 0.62, 0, 1.50), (0.34, 0.34, 0.26))], "pauldron", steel, 0.03, 2, 500), "upper." + ("L" if s < 0 else "R"))
        skin(torus((s * 0.66, 0, 1.38), 0.27, 0.04, "gold", seg=32), "upper." + ("L" if s < 0 else "R"))
    skin(tube([(0, -0.62, HZ + 0.56), (0, -0.66, HZ + 0.92)], 0.05, "gold"), "head")
    plume = []
    for a, b, r in (((0, -0.05, HZ + 1.02), (0, -0.30, HZ + 1.58), 0.17), ((0, 0.15, HZ + 1.0), (0, 0.45, HZ + 1.72), 0.20),
                    ((0, 0.35, HZ + 0.95), (0, 1.05, HZ + 1.30), 0.19)):
        plume += chain([(0, 0.02, HZ + 1.04), a, b], [0.10, r, 0.04])
    skin(fuse(plume, "plume", "red", 0.032, 4, 1200), "hat")
    skin(torus((0, 0, 1.66), 0.34, 0.11, dark), "chest")
    for size, z in (((0.11, 0.06, 0.46), 1.12), ((0.36, 0.06, 0.11), 1.22)):
        skin(slab(size, (0, -0.655, z), "gold", 0.025), "chest")
    for i in range(8):
        a = math.radians(-160 + 140 * i / 7)
        skin(ellipsoid((0.67 * math.cos(a), 0.67 * math.sin(a), 0.82), (0.045,) * 3, "gold", 2), "hips")
    # perisai di atas meja
    pts = [(-0.34, 0.30), (0.34, 0.30), (0.30, -0.10), (0.0, -0.42), (-0.30, -0.10)]
    for scale, y, m in ((1.0, -0.56, "gold"), (0.84, -0.62, "red")):
        bm = bmesh.new()
        bm.faces.new([bm.verts.new((-1.12 + x * scale, y, 0.66 + z * scale)) for x, z in pts])
        o = obj("shield", bm, m, False)
        apply(o, "SOLIDIFY", thickness=0.09, offset=0)
        skin(o, "basket")
    skin(ellipsoid((-1.12, -0.68, 0.70), (0.11, 0.07, 0.11), "gold"), "basket")


def witch(SKIN, TOP, BOT, HAIR):
    skin(fuse(chain([(0, -0.66, HZ - 0.08), (0, -0.92, HZ - 0.20), (0, -1.02, HZ - 0.34)], [0.13, 0.085, 0.05]), "nose", SKIN, 0.02, 4, 600), "head")
    skin(ellipsoid((0.10, -0.94, HZ - 0.20), (0.04, 0.04, 0.04), "freckle"), "head")
    cap_hair(HAIR, False)
    locks = []
    for s in (-1, 1):
        locks += chain([(s * 0.76, -0.05, HZ + 0.30), (s * 0.94, -0.05, HZ - 0.35), (s * 0.80, -0.14, HZ - 0.85), (s * 0.98, -0.18, HZ - 1.05)],
                       [0.20, 0.17, 0.13, 0.03])
    skin(fuse(locks, "locks", HAIR, 0.03, 3, 1800), "head")
    cone_hat("c4A3484", "gold", 0.62, 1.20)
    shoulder_cape("c4A3484")
    skin(ellipsoid((0, -0.60, 1.46), (0.11, 0.08, 0.11), "gold"), "chest")
    skin(tube([(1.16, -0.40, 0.45), (1.10, -0.46, 1.20), (1.20, -0.50, 2.00), (1.02, -0.52, 2.22)], 0.055, "wood"), "basket")
    skin(ellipsoid((1.06, -0.52, 2.02), (0.14, 0.14, 0.14), "c5AF0E0"), "basket")


def goblin(SKIN, TOP, BOT, HAIR):
    for s in (-1, 1):
        ear = fuse(chain([(s * 0.72, 0.0, HZ - 0.02), (s * 1.20, 0.05, HZ + 0.14), (s * 1.66, 0.10, HZ + 0.38)], [0.24, 0.17, 0.03]),
                   "ear", SKIN, 0.025, 4, 900)
        for v in ear.data.vertices:
            v.co.y *= 0.55
        skin(ear, "head")
        skin(tube([(s * 0.90, -0.12, HZ + 0.02), (s * 1.25, -0.08, HZ + 0.18)], 0.045, "blush", [1.0, 0.2]), "head")
    skin(torus((1.16, -0.08, HZ - 0.08), 0.10, 0.025, "gold", rot=(math.radians(90), 0, 0), seg=24), "head")
    tuft = []
    for x, lean in ((-0.18, -0.34), (0.0, 0.02), (0.20, 0.36)):
        tuft += chain([(x, -0.20, HZ + 0.68), (x + lean * 0.5, -0.28, HZ + 0.98), (x + lean, -0.22, HZ + 1.08)], [0.15, 0.09, 0.02])
    skin(fuse(tuft, "tuft", HAIR, 0.028, 3, 900), "hat")
    skin(lathe([(0, 0), (0.05, 0.02), (0, 0.13)], "cream", 10, (0.10, face_y(0.10, -0.42, 0.06), HZ - 0.47)), "mouth_idle")
    shoulder_cape("c5E4535", 1.40, 0.72)
    skin(fuse([ellipsoid((-1.12, -0.56, 0.66), (0.34, 0.30, 0.30)), ellipsoid((-1.12, -0.56, 0.98), (0.12, 0.12, 0.12))], "bag", "cC08A54", 0.03, 4, 900), "basket")
    skin(torus((-1.12, -0.56, 0.92), 0.12, 0.04, "leather", seg=24), "basket")
    skin(ellipsoid((-1.12, -0.86, 0.66), (0.11, 0.04, 0.11), "gold"), "basket")


def granny(SKIN, TOP, BOT, HAIR):
    cap_hair(HAIR, False)
    skin(fuse([ellipsoid((0, 0.16, HZ + 0.92), (0.40, 0.36, 0.34))], "bun", HAIR, 0.03, 2, 700), "hat")
    skin(torus((0, 0.16, HZ + 0.72), 0.28, 0.06, "scarf"), "hat")
    skin(tube([(-0.5, 0.16, HZ + 0.84), (0.5, 0.16, HZ + 1.10)], 0.028, "gold"), "hat")
    for s in (-1, 1):
        fringe = chain([(0, face_y(0, 0.55, 0.02), HZ + 0.60), (s * 0.42, face_y(s * 0.42, 0.44, 0.04), HZ + 0.48),
                        (s * 0.74, -0.30, HZ + 0.12)], [0.10, 0.17, 0.07])
        skin(fuse(fringe, "fringe", HAIR, 0.028, 3, 800), "head")
        skin(torus((s * 0.30, -0.86, HZ + 0.0), 0.21, 0.022, "gold", rot=(math.radians(90), 0, 0), seg=40), "head")
    skin(tube([(-0.10, -0.87, HZ + 0.06), (0, -0.90, HZ + 0.11), (0.10, -0.87, HZ + 0.06)], 0.02, "gold"), "head")
    shoulder_cape("cE7B8D0", 1.46, 0.80)
    for i in range(12):
        a = math.radians(-170 + 160 * i / 11)
        skin(ellipsoid((0.80 * math.cos(a), 0.80 * math.sin(a), 1.16), (0.07,) * 3, "cream", 2), "chest")
    skin(ellipsoid((0, -0.58, 1.46), (0.12, 0.07, 0.12), "red"), "chest")


def dragon(SKIN, TOP, BOT, HAIR):
    belly = lathe([(0, 0.16), (0.44, 0.34), (0.50, 0.80), (0.38, 1.30), (0, 1.56)], "cFFE9B0", 36, (0, 0, 0))
    for v in belly.data.vertices:
        v.co.y = v.co.y * 0.45 - 0.50
    skin(belly, "chest")
    for z in (0.62, 0.90, 1.18):
        skin(tube([(-0.36, -0.69, z), (0, -0.74, z - 0.03), (0.36, -0.69, z)], 0.018, "cE6C07A"), "chest")
    for s in (-1, 1):
        skin(fuse(chain([(s * 0.42, 0.02, HZ + 0.60), (s * 0.60, 0.10, HZ + 1.02), (s * 0.56, 0.30, HZ + 1.34)], [0.17, 0.10, 0.02]),
                  "horn", "cFFE9B0", 0.022, 3, 600), "head")
        skin(ellipsoid((s * 0.17, -1.12, HZ - 0.24), (0.055, 0.04, 0.045), "c2E5C54"), "head")
        fin = fuse(chain([(s * 0.74, 0.05, HZ + 0.05), (s * 1.16, 0.18, HZ + 0.22)], [0.19, 0.04]), "fin", "c3E9C8E", 0.024, 3, 600)
        skin(fin, "head")
        outline = [(0.45, 1.20), (1.15, 2.20), (2.00, 2.05), (1.72, 1.66), (1.98, 1.30), (1.45, 1.22), (1.55, 0.80), (0.50, 0.85)]
        bm = bmesh.new()
        bm.faces.new([bm.verts.new((s * x, 0.52, z)) for x, z in outline])
        wing = obj("wing", bm, "cF2A0B8", False)
        apply(wing, "SOLIDIFY", thickness=0.07, offset=0)
        skin(wing, "chest")
        skin(tube([(s * 0.45, 0.50, 1.20), (s * 1.15, 0.50, 2.20), (s * 2.00, 0.50, 2.05)], 0.075, "c3E9C8E", [1.2, 0.9, 0.3]), "chest")
    for i, z in enumerate((0.82, 0.55, 0.26)):
        skin(lathe([(0.13, 0), (0, 0.26)], "cFFE9B0", 10, (0, 0.02, HZ + z)), "head") if i == 0 else None
    for x, z in ((0, HZ + 0.90), (-0.0, HZ + 0.72)):
        skin(lathe([(0.11, 0), (0, 0.22)], "cFFE9B0", 10, (x, 0.36 if z < HZ + 0.8 else 0.16, z - 0.14)), "head")
    skin(fuse(chain([(0.45, 0.30, 0.35), (1.15, 0.20, 0.30), (1.45, -0.20, 0.62), (1.30, -0.40, 0.92)], [0.27, 0.18, 0.11, 0.03]),
              "tail", SKIN, 0.03, 4, 1200), "hips")


def pirate(SKIN, TOP, BOT, HAIR):
    beard = [ellipsoid((0, -0.40, HZ - 0.55), (0.52, 0.36, 0.30))]
    for x, z, r in ((-0.62, -0.22, 0.17), (0.62, -0.22, 0.17), (-0.46, -0.50, 0.21), (0.46, -0.50, 0.21), (-0.18, -0.66, 0.23), (0.18, -0.66, 0.23), (0, -0.86, 0.17)):
        beard.append(ellipsoid((x, face_y(x, max(z, -0.6), -0.02), HZ + z), (r, r * 0.8, r)))
    skin(fuse(beard, "beard", HAIR, 0.028, 3, 2200), "head")
    for s in (-1, 1):
        skin(tube([(s * 0.02, face_y(0, -0.30, 0.14), HZ - 0.27), (s * 0.24, face_y(0.24, -0.33, 0.14), HZ - 0.34), (s * 0.44, face_y(0.44, -0.28, 0.10), HZ - 0.24)],
                  0.07, HAIR, [1.1, 0.8, 0.1]), "head")
    disc(0.29, 0.02, 0.21, 0.22, 0.045, "c2B2233", 0.11, "head")
    skin(tube([(x, face_y(x, z, 0.04), HZ + z) for x, z in ((-0.72, 0.42), (-0.20, 0.34), (0.29, 0.20), (0.74, -0.06))], 0.026, "c2B2233"), "head")
    cap_hair(HAIR, False)
    skin(lathe([(0.82, 0.0), (0.74, 0.36), (0.46, 0.52), (0, 0.56)], "c3A2A44", 40, (0, 0.06, HZ + 0.56)), "hat")
    brim = lathe([(0.70, 0.02), (1.20, 0.10), (1.22, 0.16), (0.72, 0.12)], "c3A2A44", 60, (0, 0.06, HZ + 0.52))
    for v in brim.data.vertices:
        a = math.atan2(v.co.y - 0.06, v.co.x)
        r = math.hypot(v.co.x, v.co.y - 0.06)
        v.co.z += max(0, r - 0.72) * (0.52 + 0.52 * math.cos(3 * (a + math.pi / 2)))
    skin(brim, "hat")
    skin(torus((0, 0.06, HZ + 0.60), 0.81, 0.05, "gold"), "hat")
    skin(ellipsoid((0, -0.72, HZ + 0.86), (0.14, 0.06, 0.13), "cream"), "hat")
    for s in (-1, 1):
        skin(ellipsoid((s * 0.05, -0.775, HZ + 0.88), (0.033, 0.02, 0.036), "c3A2A44"), "hat")
        skin(tube([(-s * 0.20, -0.74, HZ + 0.66), (s * 0.20, -0.74, HZ + 0.80)], 0.03, "cream"), "hat")
    shoulder_cape("c8A2038", 1.44, 0.74)
    for z in (0.90, 1.14):
        for s in (-1, 1):
            skin(ellipsoid((s * 0.20, -0.66, z), (0.06, 0.045, 0.06), "gold"), "chest")
    # beo di bahu
    px = -0.92
    skin(fuse([ellipsoid((px, -0.16, 1.88), (0.22, 0.20, 0.28)), ellipsoid((px, -0.22, 2.20), (0.18, 0.18, 0.18))], "parrot", "green", 0.024, 4, 900), "chest")
    skin(lathe([(0.07, 0), (0, 0.16)], "gold", 10, (0, 0, 0)), "chest")
    parts[-1].data.transform(Matrix.Translation((px, -0.38, 2.18)) @ Matrix.Rotation(math.radians(115), 4, "X"))
    for s in (-1, 1):
        skin(ellipsoid((px + s * 0.09, -0.36, 2.26), (0.035, 0.03, 0.035), "pupil"), "chest")
        skin(ellipsoid((px + s * 0.20, -0.14, 1.86), (0.06, 0.15, 0.20), "c5A8FD8"), "chest")
    skin(tube([(px, -0.02, 1.70), (px - 0.10, 0.02, 1.36)], 0.07, "red", [1.0, 0.2]), "chest")


def robot(SKIN, TOP, BOT, HAIR):
    skin(tube([(0.18, 0, HZ + 0.66), (0.20, 0, HZ + 0.98), (0.34, 0, HZ + 1.14)], 0.04, "c8C87A8"), "hat")
    skin(ellipsoid((0.36, 0, HZ + 1.17), (0.13, 0.13, 0.13), "red"), "hat")
    for s in (-1, 1):
        for z in (0.50, -0.52):
            skin(ellipsoid((s * 0.68, -0.69, HZ + z), (0.055, 0.04, 0.055), "gold"), "head")
    skin(tube([(-0.55, -0.60, HZ + 0.66), (-0.25, -0.66, HZ + 0.70)], 0.05, "c7A5038"), "head")
    skin(torus((-1.12, -0.56, 0.62), 0.22, 0.085, "c8C87A8", rot=(math.radians(90), 0, 0), seg=32), "basket")
    for i in range(8):
        a = 6.2832 * i / 8
        skin(slab((0.11, 0.13, 0.11), (-1.12 + 0.31 * math.cos(a), -0.56, 0.62 + 0.31 * math.sin(a)), "c8C87A8", 0.02, (0, -a, 0)), "basket")


def ghost(SKIN, TOP, BOT, HAIR):
    skin(fuse(chain([(0, 0, HZ + 0.62), (0.16, 0.04, HZ + 1.02), (0.40, 0.04, HZ + 1.12)], [0.24, 0.12, 0.03]), "wisp", SKIN, 0.025, 4, 800), "hat")
    for x, z, r in ((-1.25, 1.9, 0.12), (1.30, 2.6, 0.09), (1.15, 1.2, 0.07)):
        skin(ellipsoid((x, -0.2, z), (r, r, r), "c9EC8FF", 2), "chest")
    skin(torus((0, 0, 1.62), 0.30, 0.09, "c9EC8FF"), "chest")


def princess(SKIN, TOP, BOT, HAIR):
    cap_hair(HAIR, True, 0.14)
    locks = []
    for s in (-1, 1):
        locks += chain([(s * 0.74, -0.06, HZ + 0.20), (s * 0.92, 0.04, HZ - 0.50), (s * 0.78, 0.0, HZ - 1.10), (s * 1.02, -0.10, HZ - 1.34)],
                       [0.24, 0.23, 0.18, 0.04])
    locks += chain([(0, 0.48, HZ), (0, 0.62, HZ - 0.90), (0, 0.52, HZ - 1.45)], [0.55, 0.44, 0.12])
    skin(fuse(locks, "locks", HAIR, 0.034, 3, 2600), "head")
    skin(torus((0, 0.08, HZ + 0.80), 0.42, 0.05, "gold"), "hat")
    moon = chain([(-0.30, -0.34, HZ + 1.16), (-0.18, -0.36, HZ + 0.90), (0, -0.37, HZ + 0.84), (0.18, -0.36, HZ + 0.90), (0.30, -0.34, HZ + 1.16)],
                 [0.025, 0.085, 0.11, 0.085, 0.025])
    skin(fuse(moon, "crescent", "gold", 0.018, 3, 800), "hat")
    skin(ellipsoid((0, -0.46, HZ + 1.02), (0.09, 0.07, 0.11), "c5AF0E0"), "hat")
    shoulder_cape("cDCE0FF", 1.42, 0.72)
    skin(ellipsoid((0, -0.58, 1.44), (0.11, 0.08, 0.13), "c5AF0E0"), "chest")
    for i in range(10):
        a = math.radians(-160 + 140 * i / 9)
        skin(ellipsoid((0.75 * math.cos(a), 0.75 * math.sin(a), 0.30), (0.05,) * 3, "gold", 2), "hips")


WHO = {"farmer": farmer, "knight": knight, "witch": witch, "goblin": goblin, "granny": granny, "dragon": dragon,
       "pirate": pirate, "robot": robot, "ghost": ghost, "princess": princess}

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



for who in SPEC:
    if not ONLY or who in ONLY:
        ROBOT_FACE[0] = who == "robot"
        build(who)
