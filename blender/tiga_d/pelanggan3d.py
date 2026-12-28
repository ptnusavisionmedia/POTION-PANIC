"""10 pelanggan fantasi gaya stylized. Jalankan:
blender --background --factory-startup --python pelanggan3d.py -- <folder_keluaran> [nama ...]
Warna disimpan di vertex color (alpha = kilap); UV.x = jenis bahan, UV.y = menyala.
Nama objek dipakai scenes3d/aktor.gd: body, head, armL/R, elbowL/R, lidL/R, browL/R, mouth_idle/happy/angry.
"""
import bpy, bmesh, math, random, sys
from mathutils import Vector, Matrix, noise

PAINT, SKIN, WOOD, METAL, GLASS, STONE, CLOTH, HAIR = range(8)
NECK = 2.02
HEAD = Vector((0.0, 0.0, 2.60))
SHOULDER_Z = 1.80


def rgb(h):
    return Vector((int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255))


def mix(a, b, t):
    return a.lerp(b, max(0.0, min(1.0, t)))


def g(x, c, w):
    return math.exp(-((x - c) / w) ** 2)


# ---------------------------------------------------------------- pabrik mesh
groups = {}


def put(group, o):
    groups.setdefault(group, []).append(o)
    return o


def paint(o, color, kind=PAINT, gloss=0.1, glow=0.0, shade=0.10):
    """color: Vector atau fungsi(co)->Vector. shade: gradasi terang ke atas."""
    me = o.data
    col = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    zs = [v.co.z for v in me.vertices]
    lo, hi = min(zs), max(zs)
    for i, v in enumerate(me.vertices):
        c = color(v.co) if callable(color) else color
        t = (v.co.z - lo) / (hi - lo) if hi > lo else 0.5
        k = 1.0 + shade * (t - 0.55)
        col.data[i].color = (min(1, c.x * k), min(1, c.y * k), min(1, c.z * k), gloss)
    me.color_attributes.active_color = col
    uv = me.uv_layers.new(name="UVMap")
    for d in uv.data:
        d.uv = (kind, 1.0 - glow)
    return o


def make(bm, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("m")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new("m", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def active(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def modify(o, kind, **kw):
    m = o.modifiers.new(kind, kind)
    for k, v in kw.items():
        setattr(m, k, v)
    active(o)
    bpy.ops.object.modifier_apply(modifier=m.name)


def ell(c, r, sub=4, rot=None):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    if isinstance(r, (int, float)):
        r = (r, r, r)
    bmesh.ops.scale(bm, vec=r, verts=bm.verts)
    if rot:
        bmesh.ops.rotate(bm, matrix=rot, verts=bm.verts)
    bmesh.ops.translate(bm, vec=c, verts=bm.verts)
    return make(bm)


def grid(rows, cols, fn, wrap=False, thick=0.0):
    bm = bmesh.new()
    vs = [[bm.verts.new(fn(i / (rows - 1), j / (cols if wrap else cols - 1))) for j in range(cols)] for i in range(rows)]
    for i in range(rows - 1):
        for j in range(cols if wrap else cols - 1):
            k = (j + 1) % cols
            bm.faces.new((vs[i][j], vs[i][k], vs[i + 1][k], vs[i + 1][j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
    o = make(bm)
    if thick:
        modify(o, "SOLIDIFY", thickness=thick, offset=0.0)
    return o


def lathe(profile, steps=64, at=(0, 0, 0), depth=1.0, fold=0.0, folds=11):
    """profile: [(jari-jari, z)] dari bawah ke atas, dihaluskan."""
    pts = smooth_path([Vector((r, 0, z)) for r, z in profile], 5)

    def f(u, v):
        p = pts[min(len(pts) - 1, int(round(u * (len(pts) - 1))))]
        a = v * math.tau
        k = 1.0 + fold * math.sin(a * folds) * (1.0 - u) ** 1.5
        return Vector(at) + Vector((math.sin(a) * p.x * k, -math.cos(a) * p.x * k * depth, p.z))
    return grid(len(pts), steps, f, wrap=True)


def smooth_path(pts, n):
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(pts[-1])
    return out


def tube(points, radii, sides=12, flat=1.0, n=8):
    pts = [Vector(p) for p in points]
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * len(pts)
    path = smooth_path(pts, n)
    rad = smooth_path([Vector((r, 0, 0)) for r in radii], n)
    bm = bmesh.new()
    rings, side = [], None
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        if side is None:
            side = t.orthogonal().normalized()
            if abs(t.z) > 0.6:
                side = Vector((1, 0, 0)) - t * t.x
        side = (side - t * side.dot(t)).normalized()
        up = t.cross(side)
        r = max(0.0015, rad[i].x)
        rings.append([bm.verts.new(p + (side * math.cos(math.tau * k / sides) + up * math.sin(math.tau * k / sides) * flat) * r) for k in range(sides)])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((a[k], a[j], b[j], b[k]))
    for ring, p, d in ((rings[0], path[0], path[0] - path[1]), (rings[-1], path[-1], path[-1] - path[-2])):
        r = (ring[0].co - p).length
        tip = bm.verts.new(p + d.normalized() * r * 0.75)
        for k in range(sides):
            bm.faces.new((ring[k], ring[(k + 1) % sides], tip))
    return make(bm)


def torus(c, major, minor, rot=None, depth=1.0, seg=56):
    def f(u, v):
        a, b = v * math.tau, u * math.tau
        p = Vector(((major + minor * math.cos(b)) * math.cos(a), (major + minor * math.cos(b)) * math.sin(a) * depth, minor * math.sin(b)))
        if rot:
            p = rot @ p
        return Vector(c) + p
    return grid(13, seg, f, wrap=True)


def prism(c, outline, thick, rot=None, bevel=0.012):
    """outline: [(x, z)] pada bidang depan."""
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new((x, 0, z)) for x, z in outline])
    r = bmesh.ops.extrude_face_region(bm, geom=[face])
    bmesh.ops.translate(bm, vec=(0, thick, 0), verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.translate(bm, vec=(0, -thick / 2, 0), verts=bm.verts)
    if rot:
        bmesh.ops.rotate(bm, matrix=rot, verts=bm.verts)
    bmesh.ops.translate(bm, vec=c, verts=bm.verts)
    o = make(bm, smooth=False)
    if bevel:
        modify(o, "BEVEL", width=bevel, segments=3, limit_method="ANGLE")
    return o


def star(c, r, thick=0.03, points=5, inner=0.45, rot=None):
    out = []
    for i in range(points * 2):
        a = math.pi / 2 + i * math.pi / points
        k = r if i % 2 == 0 else r * inner
        out.append((math.cos(a) * k, math.sin(a) * k))
    return prism(c, out, thick, rot, 0.008)


def fuse(parts, voxel=0.022, smooth=5, faces=5000):
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.data.remesh_voxel_size = voxel
    bpy.ops.object.voxel_remesh()
    modify(o, "SMOOTH", factor=0.6, iterations=smooth)
    n = len(o.data.polygons)
    if n * 2 > faces:
        modify(o, "DECIMATE", ratio=faces / (n * 2))
    for p in o.data.polygons:
        p.use_smooth = True
    return o


RX = lambda a: Matrix.Rotation(a, 3, "X")
RY = lambda a: Matrix.Rotation(a, 3, "Y")
RZ = lambda a: Matrix.Rotation(a, 3, "Z")


def gem(group, c, r, color, rim="FFC93C", rot=None):
    put(group, paint(ell(c, (r, r * 0.55, r * 1.15), 2, rot), rgb(color), GLASS, 0.95, 0.15, 0.6))
    for p in put(group, paint(torus(c, r * 1.12, r * 0.24, RX(math.pi / 2)), rgb(rim), METAL, 0.9)).data.polygons:
        p.use_smooth = True


# ---------------------------------------------------------------- kepala
BASE_R = Vector((0.52, 0.52, 0.59))
R = BASE_R.copy()
EX, EZ = 0.190, 0.000

# Bentuk wajah dasar; tiap pelanggan menimpa yang membedakannya.
WAJAH = {"jaw": 0.24, "chin": 0.045, "chin_w": 0.0, "chin_out": 0.020, "cheek": 0.03, "bone": 0.03, "hollow": 0.0,
         "ridge": 0.025, "socket": 0.060, "forehead": 0.0, "nose": 0.085, "nose_z": -0.190, "nose_w": 0.034, "tip": 0.052,
         "alae": 0.058, "hook": 0.0, "eye_r": 0.088, "ex": 0.190, "eye_tilt": 0.0, "lid_low": 0.60, "mouth_z": -0.335,
         "mouth_w": 0.135, "lip_up": 0.026, "lip_low": 0.038, "smile": 0.016, "brow_w": 0.022, "brow_h": 0.135,
         "arch": 0.030, "ears": 1.0, "wrinkle": 0.0, "stubble": 0.0, "snout": 0.0, "r": (0.52, 0.52, 0.59)}


class Face:
    def __init__(self, s):
        self.s = s

    def shape(self, d):
        s = self.s
        p = Vector((d.x * R.x, d.y * R.y, d.z * R.z))
        low = max(0.0, -d.z - 0.10) / 0.90
        p.x *= (1.0 - s["jaw"] * low ** 1.4) * (1.0 + s["bone"] * g(d.z, -0.10, 0.17) + s["cheek"] * g(d.z, -0.42, 0.22)
                                                - s["hollow"] * g(d.z, -0.42, 0.15) + s["chin_w"] * g(d.z, -0.80, 0.17))
        front = max(0.0, -d.y)
        if d.y < 0:
            near = min(1.0, front * 2.2)
            p.y *= 1.0 - 0.10 * front ** 3 + s["forehead"] * g(d.z, 0.55, 0.25) * front
            p.z -= s["chin"] * g(d.z, -0.90, 0.22) * front
            p.y -= s["chin_out"] * g(p.x, 0, 0.13) * g(d.z, -0.80, 0.12) * near
            p.y -= s["ridge"] * g(p.z, EZ + 0.125, 0.055) * math.exp(-(p.x / 0.33) ** 4) * near
            for sx in (-EX, EX):
                p.y += s["socket"] * math.exp(-(((p.x - sx) / 0.115) ** 4 + ((p.z - EZ) / 0.088) ** 4)) * near
            p.y -= 0.022 * g(p.x, 0, 0.17) * g(p.z, s["mouth_z"], 0.085) * near
            if s["snout"]:
                p.y -= s["snout"] * math.exp(-((p.x / 0.27) ** 4 + ((p.z + 0.25) / 0.17) ** 4)) * near
        return p

    def at(self, x, z, out=0.0):
        """Titik di permukaan wajah (koordinat dunia)."""
        dx, dz = x / R.x, z / R.z
        for _ in range(12):
            dy = -math.sqrt(max(0.02, 1.0 - dx * dx - dz * dz))
            p = self.shape(Vector((dx, dy, dz)).normalized())
            dx += (x - p.x) / R.x * 0.8
            dz += (z - p.z) / R.z * 0.8
        return HEAD + Vector((x, p.y - out, z))


def nose_parts(s, face):
    """Batang hidung, ujung, dan cuping; dilebur ke kepala."""
    nz, n, w, t = s["nose_z"], s["nose"], s["nose_w"], s["tip"]
    top = face.at(0.0, EZ + 0.045, -0.015)
    mid = face.at(0.0, (EZ + nz) * 0.5 + 0.01, n * 0.42 + s["hook"])
    tip = face.at(0.0, nz + 0.005 - s["hook"] * 0.6, n - t * 0.35)
    parts = [tube([top, mid, tip], [w * 0.70, w, t * 0.80], 16), ell(tip, (t, t * 0.95, t * 0.90), 3)]
    for side in (-1, 1):
        parts.append(ell(face.at(side * s["alae"], nz - 0.012, n * 0.30), (t * 0.74, t * 0.72, t * 0.62), 3))
    return parts, tip


def ear_parts(s):
    parts = []
    k = s["ears"]
    for side in (-1, 1):
        c = HEAD + Vector((side * (R.x + 0.012), 0.05, -0.04))
        rot = RZ(side * 0.45)
        rim = [c + rot @ Vector((side * 0.014 * math.cos(a), math.cos(a) * 0.062 * k + 0.006, math.sin(a) * 0.115 * k)) for a in [math.tau * i / 20 for i in range(21)]]
        parts.append(tube(rim, 0.026 * k, 10, 1.0, 2))
        parts.append(ell(c + Vector((-side * 0.014, 0.0, 0.0)), (0.028, 0.062 * k, 0.108 * k), 3, rot))
        parts.append(ell(c + Vector((0, -0.012, -0.108 * k)), 0.036 * k, 3))
    return parts


def make_head(spec):
    global R, EX
    for key, value in WAJAH.items():
        spec.setdefault(key, value)
    R = Vector(spec["r"])
    EX = spec["ex"]
    face = Face(spec)
    skin = rgb(spec["skin"])
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1)
    for v in bm.verts:
        v.co = HEAD + face.shape(v.co.normalized())
    parts = [make(bm)]
    tip = None
    if spec["nose"]:
        noses, tip = nose_parts(spec, face)
        parts += noses
    if spec["ears"]:
        parts += ear_parts(spec)
    head = fuse(parts, 0.0125, 3, 17000)
    blush = rgb(spec.get("blush", "F0707A"))
    nz, mz, mw = spec["nose_z"], spec["mouth_z"], spec["mouth_w"]

    def tone(co):
        p = co - HEAD
        c = skin * (1.0 + 0.045 * noise.noise(p * 11.0))
        front_side = p.y < -0.1
        if front_side:
            for sx in (-1, 1):
                c = mix(c, blush, 0.34 * math.exp(-(((p.x - sx * 0.27) / 0.12) ** 2 + ((p.z + 0.17) / 0.085) ** 2)))
                # bayang lekuk mata
                c = mix(c, c * Vector((0.80, 0.70, 0.74)), 0.55 * math.exp(-(((p.x - sx * EX) / 0.125) ** 4 + ((p.z - EZ - 0.01) / 0.092) ** 4)))
            if tip is not None:
                c = mix(c, blush, 0.30 * math.exp(-((co - tip).length / 0.055) ** 2))
                for sx in (-1, 1):  # lubang hidung
                    hole = tip + Vector((sx * spec["tip"] * 0.62, -0.005, -spec["tip"] * 0.72))
                    c = mix(c, c * 0.42, math.exp(-((co - hole).length / 0.022) ** 4))
                c = mix(c, c * 0.82, g(p.x, 0, 0.05) * g(p.z, nz - 0.085, 0.022))  # bayang bawah hidung
        if spec.get("freckles") and front_side:
            if noise.noise(p * 40.0) > 0.40 and abs(p.z + 0.14) < 0.085 and abs(p.x) < 0.34:
                c = mix(c, rgb("A8603A"), 0.55)
        if spec["stubble"] and p.y < 0.05:
            area = math.exp(-((p.z - mz + 0.07) / 0.14) ** 4) * (1.0 - 0.9 * g(p.x, 0, mw) * g(p.z, mz, 0.05))
            c = mix(c, c * Vector((0.62, 0.62, 0.70)), spec["stubble"] * area * (0.75 + 0.25 * noise.noise(p * 70.0)))
        if spec["wrinkle"] and front_side:
            line = 0.0
            for zz in (0.265, 0.330):  # kening
                line = max(line, g(p.z, zz + 0.012 * math.cos(p.x * 9), 0.009) * math.exp(-(p.x / 0.22) ** 4))
            for sx in (-1, 1):
                t = max(0.0, min(1.0, (nz - p.z) / max(0.05, nz - mz + 0.02)))  # garis senyum
                xx = sx * (spec["alae"] + 0.035 + (mw + 0.02 - spec["alae"] - 0.035) * t)
                if mz - 0.02 < p.z < nz + 0.02:
                    line = max(line, g(p.x, xx, 0.011))
                for k in (-1, 0, 1):  # sudut mata
                    ax = sx * (EX + spec["eye_r"] * 1.55)
                    if 0 < (p.x - ax) * sx < 0.075:
                        line = max(line, g(p.z, EZ + k * (0.014 + (p.x - ax) * sx * 0.45), 0.007))
                line = max(line, g(p.z, EZ - spec["eye_r"] * 1.35 - 0.6 * (abs(p.x) - EX) ** 2, 0.008) * g(p.x, sx * EX, 0.07))
            c = mix(c, c * Vector((0.72, 0.58, 0.60)), spec["wrinkle"] * line)
        if spec.get("scar"):
            a, b = Vector((-0.30, 0, 0.10)), Vector((-0.20, 0, -0.24))
            q = Vector((p.x, 0, p.z))
            t = max(0.0, min(1.0, (q - a).dot(b - a) / (b - a).length_squared))
            if front_side and (q - a.lerp(b, t)).length < 0.013:
                c = mix(c, rgb("C4655A"), 0.8)
        if spec.get("scales"):
            a = noise.voronoi(p * 10.0)[0]
            c = mix(c, c * 0.68, max(0.0, 1.0 - (a[1] - a[0]) * 7.0) * (1.0 if p.y > -0.2 or p.z > 0.2 else 0.3))
            if p.y < -0.3:  # moncong lebih terang
                c = mix(c, rgb("8DF0D2"), g(p.x, 0, 0.30) * g(p.z, -0.30, 0.14))
        return c
    put("head", paint(head, tone, SKIN if not spec.get("scales") else PAINT, 0.16, spec.get("glow", 0.0), 0.06))
    put("head", paint(tube([(0, 0.06, 1.62), (0, 0.04, NECK), (0, 0.02, NECK + 0.22)], [0.21, 0.17, 0.19], 24), skin * 0.90, SKIN, 0.1, spec.get("glow", 0.0)))
    return face


def eyes(spec, face):
    iris = rgb(spec["iris"])
    r = spec["eye_r"]
    skin = rgb(spec["skin"])
    lash = rgb(spec.get("lash", "2E1C28"))
    glow = spec.get("glow", 0.0)
    for s, tag in ((-1.0, "L"), (1.0, "R")):
        surf = face.at(s * EX, EZ)
        c = Vector((s * EX, surf.y + r * 0.52, surf.z))
        put("head", paint(ell(c, r, 4), rgb(spec.get("sclera", "EFE7E4")), GLASS, 0.7, 0.18, 0.3))

        def cap(rad, ang, c=c, s=s):
            axis = Vector((-s * 0.05, -1.0, -0.03)).normalized()
            a1 = axis.orthogonal().normalized()
            a2 = axis.cross(a1)

            def f(u, v):
                t = 0.001 + u * ang
                q = v * math.tau
                return c + (axis * math.cos(t) + (a1 * math.cos(q) + a2 * math.sin(q)) * math.sin(t)) * rad
            return grid(9, 36, f, wrap=True)

        def iris_tone(co, c=c):
            h = (co.z - c.z) / (r * 0.5)
            d = math.hypot(co.x - c.x, co.z - c.z) / (r * math.sin(0.56))
            col = mix(iris.lerp(rgb("FFFFFF"), 0.30), iris * 0.55, h * 0.7 + 0.55)
            col *= 1.0 + 0.18 * math.sin(math.atan2(co.z - c.z, co.x - c.x) * 23)
            return col * 0.40 if d > 0.82 else col
        put("head", paint(cap(r * 1.008, 0.56), iris_tone, GLASS, 0.9, 0.22, 0.0))
        if spec.get("slit"):
            put("head", paint(ell(c + Vector((0, -r * 0.99, 0)), (r * 0.09, r * 0.05, r * 0.40), 3), rgb("140A18"), GLASS, 0.9))
        else:
            put("head", paint(cap(r * 1.016, 0.24), rgb("140A18"), GLASS, 0.9, 0.0, 0.0))
        for dx, dz, k in ((0.20, 0.24, 0.11), (-0.16, -0.16, 0.05)):
            d = Vector((dx - s * 0.05, -1.0, dz)).normalized()
            put("head", paint(ell(c + d * r * 1.02, (r * k, r * k * 0.5, r * k), 2), rgb("FFFFFF"), PAINT, 0.9, 0.9))
        tilt = spec["eye_tilt"]

        def edge(a, rad, up, c=c, s=s, tilt=tilt):  # a: -1 sudut kiri .. 1 sudut kanan
            x = a * rad * 0.98
            z = up * r * (1.0 - a * a) + tilt * s * a * r
            y = -math.sqrt(max(0.0, rad * rad - x * x - z * z))
            return c + Vector((x, y, z))
        # kelopak atas: setengah bola yang diputar aktor.gd
        lr = r * 1.11
        lid = grid(13, 40, lambda u, v: c + Vector((math.cos(v * math.tau) * math.cos(u * math.pi / 2) * lr,
                                                   math.sin(v * math.tau) * math.cos(u * math.pi / 2) * lr,
                                                   math.sin(u * math.pi / 2) * lr)), wrap=True)
        put("lid" + tag, paint(lid, skin * 0.94, SKIN, 0.14, glow, 0.05))
        rim = [c + Vector((math.cos(a) * lr * 1.01, math.sin(a) * lr * 1.01, 0.002)) for a in [math.pi * (1.04 + 0.92 * k / 12) for k in range(13)]]
        thick = 0.010 if spec.get("girl") else 0.007
        put("lid" + tag, paint(tube(rim, [0.002] + [thick] * 11 + [0.002], 8, 1.0, 3), lash, PAINT, 0.3))
        if spec.get("girl"):
            for k in range(4):
                ang = math.pi * (1.5 + s * (0.16 + 0.085 * k))
                base = c + Vector((math.cos(ang) * lr, math.sin(ang) * lr, 0.0))
                out = Vector((math.cos(ang), math.sin(ang), 0))
                put("lid" + tag, paint(tube([base, base + out * 0.020 + Vector((s * 0.008, 0, 0.008)), base + out * 0.024 + Vector((s * 0.022, 0, 0.026))], [0.0065, 0.004, 0.0008], 6, 1.0, 3), lash))
        groups_origin["lid" + tag] = c
        # kelopak bawah dan garis lipatan: membentuk mata almond
        low = [edge(a, r * 1.075, -spec["lid_low"]) for a in (-1, -0.66, -0.33, 0, 0.33, 0.66, 1)]
        put("head", paint(tube(low, [0.008, 0.015, 0.018, 0.019, 0.018, 0.015, 0.008], 10, 0.8, 4), skin * 0.95, SKIN, 0.12, glow, 0.04))
        line = [p + Vector((0, -0.012, -0.002)) for p in low]
        put("head", paint(tube(line, [0.001, 0.003, 0.0038, 0.004, 0.0038, 0.003, 0.001], 6, 1.0, 4), mix(skin, lash, 0.55), PAINT, 0.2, glow))
        crease = [edge(a, r * 1.20, 0.98) + Vector((0, -0.004, 0.004)) for a in (-0.95, -0.6, -0.2, 0.2, 0.6, 0.95)]
        put("head", paint(tube(crease, [0.002, 0.009, 0.011, 0.011, 0.009, 0.002], 8, 0.7, 4), skin * 0.86, SKIN, 0.1, glow, 0.02))
        # alis: mengikuti tonjolan tulang, lalu helai rambut halus
        bz, arch, w = EZ + spec["brow_h"], spec["arch"], spec["brow_w"]
        shape = ((-0.105, -0.018), (-0.045, arch * 0.55), (0.040, arch), (0.110, -0.004 + arch * 0.3))
        pts = [face.at(s * (EX + x), bz + z + tilt * x * 0.3, 0.014) for x, z in shape]
        put("brow" + tag, paint(tube(pts, [w * 0.95, w, w * 0.72, w * 0.18], 10, 0.55, 6), rgb(spec["brow"]), HAIR, 0.2))
        path = smooth_path(pts, 5)
        for i in range(1, len(path) - 1 if spec.get("hairs", True) else 1):
            base = path[i] + Vector((0, -w * 0.45, -w * 0.35))
            put("brow" + tag, paint(tube([base, base + Vector((s * 0.030, -0.004, w * 0.95))], [w * 0.20, 0.0008], 5, 1.0, 2), rgb(spec["brow"]) * (0.85 + 0.3 * (i % 3) / 2), HAIR, 0.25))
        groups_origin["brow" + tag] = face.at(s * EX, bz, 0.02)


def surface_strip(face, x0, x1, top, bottom, out, cols=24, rows=9):
    return grid(rows, cols, lambda u, v: face.at(x0 + (x1 - x0) * v, top(x0 + (x1 - x0) * v) * (1 - u) + bottom(x0 + (x1 - x0) * v) * u, out))


def lip(face, w, top, bottom, bulge, color):
    """Bibir bervolume antara garis atas dan bawah."""
    def f(u, v):
        x = -w + 2 * w * v
        return face.at(x, top(x) * (1 - u) + bottom(x) * u, 0.004 + bulge * math.sin(math.pi * u) * max(0.0, 1 - (x / w) ** 2) ** 0.5)
    return paint(grid(9, 33, f), color, SKIN, 0.45, 0.0, 0.10)


def mouths(spec, face):
    z, w, up, low, smile = spec["mouth_z"], spec["mouth_w"], spec["lip_up"], spec["lip_low"], spec["smile"]
    color = rgb(spec.get("lip", "C4606A"))
    dark = rgb("4A1028")
    env = lambda x, k: max(0.0, 1.0 - (x / k) ** 2)
    bow = lambda x: 1.0 - 0.34 * g(x, 0, w * 0.16) + 0.14 * g(abs(x), w * 0.30, w * 0.18)

    def lips(group, mid_up, mid_low, k):
        put(group, lip(face, w * k, lambda x: mid_up(x) + up * env(x, w * k) ** 0.75 * bow(x), mid_up, 0.018, color * 0.86))
        put(group, lip(face, w * k, mid_low, lambda x: mid_low(x) - low * env(x, w * k) ** 0.65, 0.024, color))

    def line(group, curve, k, thick, col):
        pts = [face.at(x * w * k, curve(x * w * k), 0.016 if abs(x) < 0.95 else 0.006) for x in (-1, -0.75, -0.45, -0.15, 0.15, 0.45, 0.75, 1)]
        put(group, paint(tube(pts, [thick * 0.35] + [thick] * 6 + [thick * 0.35], 8, 0.8, 4), col, PAINT, 0.25))

    rest = lambda x: z + smile * (x / w) ** 2
    lips("mouth_idle", rest, rest, 1.0)
    line("mouth_idle", rest, 1.02, 0.0055, dark)

    top = lambda x: z + 0.008 + 0.036 * (x / w) ** 2
    bot = lambda x: top(x) - 0.092 * env(x, w) ** 0.8
    put("mouth_happy", paint(surface_strip(face, -w, w, top, bot, 0.008), dark, PAINT, 0.1))
    put("mouth_happy", paint(surface_strip(face, -w * 0.82, w * 0.82, lambda x: top(x) - 0.002, lambda x: top(x) - 0.030 * env(x, w * 0.82) ** 0.4, 0.015), rgb("FFF6E8"), GLASS, 0.6, 0.2))
    put("mouth_happy", paint(surface_strip(face, -w * 0.58, w * 0.58, lambda x: bot(x) + 0.036 * env(x, w * 0.58), lambda x: bot(x) + 0.004, 0.015), rgb("E86078"), PAINT, 0.4))
    lips("mouth_happy", top, bot, 1.02)

    grim = lambda x: z - 0.004 - 0.040 * (x / w) ** 2
    lips("mouth_angry", grim, lambda x: grim(x) - 0.026 * env(x, w * 0.9) ** 0.8, 0.95)
    put("mouth_angry", paint(surface_strip(face, -w * 0.9, w * 0.9, grim, lambda x: grim(x) - 0.026 * env(x, w * 0.9) ** 0.8, 0.008), dark, PAINT, 0.1))
    put("mouth_angry", paint(surface_strip(face, -w * 0.62, w * 0.62, lambda x: grim(x) - 0.002, lambda x: grim(x) - 0.015 * env(x, w * 0.62) ** 0.3, 0.014), rgb("FFF0DC"), GLASS, 0.6, 0.15))


# ---------------------------------------------------------------- rambut
def strands(co, color):
    """Alur helai rambut: variasi terang-gelap memanjang ke bawah."""
    k = 1.0 + 0.15 * noise.noise(Vector((co.x * 34.0, co.y * 34.0, co.z * 4.5))) + 0.07 * noise.noise(Vector((co.x * 80.0, co.y * 80.0, co.z * 9.0)))
    return Vector((color.x * k, color.y * k, color.z * k))


def hair_cap(face, color, edge, puff=1.05, group="head"):
    """Lapisan rambut di kepala; edge(a) = batas bawah (z lokal) pada sudut a (0 = depan)."""
    def f(u, v):
        a = v * math.tau
        zl = max(-0.95, min(0.95, edge(a) / R.z))
        el = math.asin(zl) + (math.pi / 2 - math.asin(zl)) * u
        d = Vector((math.sin(a) * math.cos(el), -math.cos(a) * math.cos(el), math.sin(el)))
        return HEAD + face.shape(d) * (puff + 0.009 * math.sin(a * 31 + el * 5) * (1.0 - u) + 0.006 * math.sin(a * 67) * (1.0 - u))
    tone = color if callable(color) else (lambda co: strands(co, color))
    put(group, paint(grid(26, 104, f, wrap=True, thick=0.02), tone, HAIR, 0.35, 0.0, 0.25))


def lock(points, width, color, group="head", flat=0.55):
    """Satu gumpal rambut meruncing."""
    n = len(points)
    radii = [width * (0.55 if i == 0 else 1.0 if i < n - 1 else 0.05) for i in range(n)]
    base = color
    tip = mix(color, rgb("FFFFFF"), 0.22)
    z0, z1 = points[0][2], points[-1][2]
    put(group, paint(tube(points, radii, 12, flat, 7), lambda co: strands(co, mix(base * 0.88, tip, (z0 - co.z) / max(0.05, z0 - z1))), HAIR, 0.45, 0.0, 0.2))


def on_head(face, a, el, puff=1.08):
    d = Vector((math.sin(a) * math.cos(el), -math.cos(a) * math.cos(el), math.sin(el)))
    return HEAD + face.shape(d) * puff


def bangs(face, color, side=1.0, n=6, low=0.55):
    for k in range(n):
        a = -0.85 + 1.7 * k / (n - 1)
        lock([on_head(face, -0.35 * side, 1.30, 1.06), on_head(face, a * 0.75, 0.92, 1.13), on_head(face, a + 0.10 * side, low + 0.10 * abs(a), 1.10)], 0.105, color)


def long_hair(face, color, length, n=15, wave=0.05, curl=0.0, width=0.115):
    for k in range(n):
        a = math.radians(72) + math.radians(216) * k / (n - 1)
        top = on_head(face, a, 0.95, 1.05)
        mid = on_head(face, a, 0.15, 1.13)
        out = Vector((mid.x, mid.y, 0)).normalized()
        pts = [on_head(face, a, 1.35, 1.03), top, mid]
        for i in range(1, 4):
            u = i / 3
            side = Vector((-out.y, out.x, 0)) * math.sin(u * 7 + k * 1.7) * wave
            pts.append(mid + out * (0.06 * u + curl * u * u) + side + Vector((0, 0, -length * u + curl * u * u * u)))
        lock(pts, width, color)


# ---------------------------------------------------------------- badan
def torso(spec, color, wide=1.0, tone=None):
    prof = [(0.02, 0.18), (0.52, 0.24), (0.50, 0.55), (0.42, 1.02), (0.47, 1.40), (0.52, 1.68), (0.45, 1.90), (0.28, 2.02), (0.05, 2.07)]
    o = lathe([(r * wide, z) for r, z in prof], 96, depth=0.78)
    put("body", paint(o, tone or color, CLOTH, 0.08, spec.get("glow", 0.0), 0.35))


def belt(color, buckle="FFC93C", wide=1.0, z=1.02):
    put("body", paint(torus((0, 0, z), 0.43 * wide, 0.060, depth=0.79), rgb(color), PAINT, 0.3))
    put("body", paint(prism((0, -0.43 * wide * 0.79 - 0.055, z), [(-0.10, -0.085), (0.10, -0.085), (0.10, 0.085), (-0.10, 0.085)], 0.05, bevel=0.022), rgb(buckle), METAL, 0.9))


def front(z, wide=1.0):
    """Kedalaman permukaan depan badan pada ketinggian z."""
    prof = [(0.2, 0.52), (0.55, 0.50), (1.02, 0.42), (1.40, 0.47), (1.68, 0.52), (1.90, 0.45), (2.02, 0.28)]
    r = prof[0][1]
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
        if z0 <= z <= z1:
            r = r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return -r * wide * 0.78


def trim(points, color, r=0.028, group="body", kind=METAL):
    put(group, paint(tube(points, r, 10), rgb(color), kind, 0.85 if kind == METAL else 0.3))


def buttons(zs, color="FFC93C", x=0.0, wide=1.0):
    for z in zs:
        put("body", paint(ell((x, front(z, wide) - 0.012, z), (0.040, 0.026, 0.040), 3), rgb(color), METAL, 0.9))


def collar(color, z=1.97, wide=1.0, points=9, drop=0.17, kind=CLOTH):
    """Kerah bergerigi melingkar."""
    def f(u, v):
        a = v * math.tau
        r = (0.24 + 0.32 * u) * wide
        tri = abs(((v * points) % 1.0) - 0.5) * 2
        return Vector((math.sin(a) * r, -math.cos(a) * r * 0.80, z + 0.09 - u * (0.14 + drop * tri * u)))
    put("body", paint(grid(8, points * 8, f, wrap=True, thick=0.03), rgb(color), kind, 0.2))


def cape(inner, outer, wide=1.0, low=0.35, trim_color="FFC93C"):
    def f(u, v):
        a = math.radians(68) + math.radians(224) * v
        r = (0.32 + 0.52 * (1 - u) ** 0.7) * wide * (1.0 + 0.07 * math.sin(v * 31) * (1 - u))
        return Vector((math.sin(a) * r, -math.cos(a) * r * 0.80 + 0.05, low + (1.98 - low) * u))
    o = grid(24, 56, f, thick=0.035)
    put("body", paint(o, lambda co: rgb(outer) if co.y > 0.02 else rgb(inner), CLOTH, 0.12, 0.0, 0.45))
    trim([f(0, k / 40) for k in range(41)], trim_color, 0.022)


def arms(spec, sleeve, cuff=None, glove=None, puff=False, wide=1.0, kind=CLOTH):
    skin = rgb(spec["skin"])
    hand_c = rgb(glove) if glove else skin
    glow = spec.get("glow", 0.0)
    for s, tag in ((-1.0, "L"), (1.0, "R")):
        sh = Vector((s * 0.50 * wide, 0.0, SHOULDER_Z))
        el = sh + Vector((s * 0.22, -0.02, -0.50))
        wr = el + Vector((s * 0.02, -0.30, -0.26))
        groups_origin["arm" + tag] = sh
        groups_origin["elbow" + tag] = el
        col = rgb(sleeve)
        up = fuse([ell(sh + Vector((-s * 0.05, 0, -0.035)), 0.150 if not puff else 0.21, 3), tube([sh, sh.lerp(el, 0.55), el], [0.145, 0.125, 0.12], 16)], faces=2600)
        put("arm" + tag, paint(up, col, kind, 0.1 if kind != METAL else 0.8, glow, 0.3))
        fore = tube([el, el.lerp(wr, 0.55), wr], [0.122, 0.125, 0.095], 18)
        put("elbow" + tag, paint(fore, col, kind, 0.1 if kind != METAL else 0.8, glow, 0.3))
        put("elbow" + tag, paint(ell(el, 0.121, 3), col, kind, 0.1, glow, 0.3))
        d = (wr - el).normalized()
        if cuff:
            rot = Vector((0, 0, 1)).rotation_difference(d).to_matrix()
            put("elbow" + tag, paint(torus(wr - d * 0.015, 0.102, 0.040, rot), rgb(cuff), METAL if kind == METAL else PAINT, 0.6, glow))
        # tangan: telapak, tiga jari, ibu jari dilebur jadi satu
        pc = wr + d * 0.10
        parts = [ell(pc, (0.095, 0.11, 0.070), 3), tube([wr - d * 0.03, pc], [0.075, 0.085], 14)]
        for k in (-1, 0, 1):
            base = pc + Vector((k * 0.055, -0.045, 0.0))
            parts.append(tube([base, base + Vector((k * 0.014, -0.085, -0.018)), base + Vector((k * 0.018, -0.125, -0.070))], [0.038, 0.034, 0.029], 10))
        parts.append(tube([pc + Vector((-s * 0.06, -0.01, 0)), pc + Vector((-s * 0.13, -0.06, -0.01)), pc + Vector((-s * 0.14, -0.11, -0.04))], [0.045, 0.038, 0.030], 10))
        put("elbow" + tag, paint(fuse(parts, 0.012, 4, 2600), hand_c, SKIN if not glove else PAINT, 0.15, glow, 0.1))


def wings(color, vein, z=1.75, size=1.0, shape="leaf"):
    for s in (-1.0, 1.0):
        root = Vector((s * 0.34, 0.42, z))
        lobes = [((0.95, 0.72), 0.34), ((0.82, -0.30), 0.24)] if shape == "leaf" else [((1.15, 0.55), 0.0)]
        for (tx, tz), w in lobes:
            tip = root + Vector((s * tx * size, 0.14, tz * size))
            axis = tip - root
            side = Vector((-axis.z, 0, axis.x)).normalized()
            o = grid(18, 16, lambda u, v: root + axis * u + side * (v - 0.5) * 2 * w * size * math.sin(math.pi * u ** 0.75) ** 0.8, thick=0.012)
            put("body", paint(o, lambda co: mix(rgb(color), rgb("FFFFFF"), (co - root).length / axis.length * 0.65 - 0.1), GLASS, 0.8, 0.35, 0.0))
            for k in (-0.55, 0.0, 0.55):
                pts = [root + axis * u + side * k * w * size * math.sin(math.pi * u ** 0.75) + Vector((0, -0.018, 0)) for u in (0.0, 0.35, 0.65, 0.92)]
                put("body", paint(tube(pts, [0.018, 0.013, 0.008, 0.002], 6), rgb(vein), PAINT, 0.6, 0.3))


def leaf_shape(c, length, width, rot, color, group="head"):
    out = [(width * math.sin(math.pi * k / 14) ** 0.9, length * k / 14) for k in range(15)]
    out += [(-width * math.sin(math.pi * k / 14) ** 0.9, length * k / 14) for k in range(13, 0, -1)]
    put(group, paint(prism(c, out, 0.022, rot, 0.006), rgb(color), PAINT, 0.35, 0.05, 0.4))
    put(group, paint(tube([Vector(c) + rot @ Vector((0, -0.016, length * t)) for t in (0.0, 0.45, 0.9)], [0.012, 0.008, 0.002], 6), mix(rgb(color), rgb("FFFFFF"), 0.35)))


# ---------------------------------------------------------------- pelanggan
def farmer():
    """Peri kebun: topi jerami berdaun, rambut jahe, terusan kebun, labu mini."""
    s = {"skin": "F2B088", "iris": "3C8A44", "brow": "9A4518", "lip": "C25E58", "freckles": True,
         # petani muda: wajah hati, pipi penuh, hidung pendek mencuat, mata bulat lebar
         "r": (0.53, 0.51, 0.57), "jaw": 0.30, "cheek": 0.07, "chin": 0.030, "nose": 0.066, "nose_z": -0.175, "tip": 0.050,
         "nose_w": 0.030, "eye_r": 0.094, "ex": 0.200, "mouth_w": 0.140, "smile": 0.026, "arch": 0.034}
    f = make_head(s)
    eyes(s, f)
    mouths(s, f)
    hair = rgb("D9661F")
    hair_cap(f, hair, lambda a: 0.34 if math.cos(a) > 0.6 else -0.12 if math.cos(a) > -0.2 else -0.32)
    bangs(f, hair, 1.0, 5, 0.62)
    for side in (-1, 1):
        for k in range(3):
            a = side * (1.25 + 0.3 * k)
            lock([on_head(f, a, 0.7, 1.04), on_head(f, a, 0.1, 1.12), on_head(f, a + side * 0.12, -0.45 - 0.05 * k, 1.16)], 0.10, hair)
    for side in (-1, 1):  # telinga runcing
        put("head", paint(tube([HEAD + Vector((side * 0.55, 0.02, -0.06)), HEAD + Vector((side * 0.70, 0.04, 0.02)), HEAD + Vector((side * 0.80, 0.06, 0.16))], [0.11, 0.075, 0.004], 14, 0.45), rgb(s["skin"]), SKIN, 0.15))
    straw = lambda co: rgb("FFD35C") * (1.0 + 0.10 * math.sin(math.atan2(co.x, co.y) * 34) * math.sin(math.hypot(co.x, co.y) * 46))
    tilt = RX(-0.16)
    base = HEAD + Vector((0, 0.04, 0.40))
    brim = lathe([(0.98, 0.0), (0.82, 0.035), (0.50, 0.05)], 80)
    brim.data.transform(Matrix.Translation(base) @ tilt.to_4x4())
    modify(brim, "SOLIDIFY", thickness=0.045, offset=0.0)
    put("head", paint(brim, straw, WOOD, 0.1))
    crown = lathe([(0.53, 0.03), (0.47, 0.25), (0.34, 0.38), (0.02, 0.42)], 64)
    crown.data.transform(Matrix.Translation(base) @ tilt.to_4x4())
    put("head", paint(crown, straw, WOOD, 0.1))
    put("head", paint(torus(base + tilt @ Vector((0, 0, 0.11)), 0.515, 0.050, tilt), rgb("E8423F"), CLOTH, 0.2))
    hb = base + tilt @ Vector((0.44, -0.30, 0.14))
    for k, a in enumerate((-0.7, 0.1, 0.9)):
        leaf_shape(hb, 0.34 - 0.03 * k, 0.085, RY(a) @ RX(0.1), "4FC44A")
    for k in range(5):  # bunga di topi
        a = math.tau * k / 5
        put("head", paint(ell(hb + Vector((math.cos(a) * 0.075, -0.05, math.sin(a) * 0.075)), (0.055, 0.03, 0.055), 3), rgb("FFFFFF"), PAINT, 0.3))
    put("head", paint(ell(hb + Vector((0, -0.075, 0)), 0.045, 3), rgb("FFB020"), PAINT, 0.5))
    torso(s, rgb("58C152"), 1.05, lambda co: rgb("2F7FD6") if co.z < 1.40 else rgb("6FD35A"))
    for side in (-1, 1):
        trim([(side * 0.20, front(1.38, 1.05) - 0.02, 1.36), (side * 0.27, front(1.70, 1.05) - 0.03, 1.70), (side * 0.30, -0.16, 1.98)], "2F7FD6", 0.045, "body", PAINT)
        put("body", paint(ell((side * 0.20, front(1.38, 1.05) - 0.05, 1.37), 0.052, 3), rgb("FFC93C"), METAL, 0.9))
    trim([(math.sin(a) * 0.475, -math.cos(a) * 0.475 * 0.79, 1.40) for a in [math.tau * k / 40 for k in range(41)]], "1F5FA8", 0.022, "body", PAINT)
    pk = Vector((0, front(1.22, 1.05) - 0.03, 1.22))
    for k in range(5):  # saku berisi labu
        put("body", paint(ell(pk + Vector(((k - 2) * 0.045, -0.02 - 0.02 * (2 - abs(k - 2)), 0.05)), (0.062, 0.07, 0.095), 3), rgb("FF8A1E"), PAINT, 0.45))
    put("body", paint(tube([pk + Vector((0, -0.06, 0.13)), pk + Vector((0.02, -0.07, 0.20))], [0.022, 0.012], 8), rgb("4FA83A")))
    collar("FFF2D0", 1.96, 0.85, 7, 0.08)
    buttons((1.52, 1.68), "FFF2D0", wide=1.05)
    arms(s, "58C152", cuff="FFF2D0", wide=1.05)


def knight():
    """Paladin matahari: helm bersayap berjambul, zirah perak biru, batu permata."""
    s = {"skin": "E8AE84", "iris": "2F6CB8", "brow": "9A6418", "lip": "B8655A",
         # paladin: rahang persegi, dagu kuat, hidung lurus, alis tebal rendah
         "r": (0.53, 0.52, 0.61), "jaw": 0.06, "chin_w": 0.12, "chin": 0.070, "chin_out": 0.040, "bone": 0.06, "hollow": 0.045,
         "ridge": 0.055, "nose": 0.105, "nose_w": 0.040, "tip": 0.052, "nose_z": -0.200, "eye_r": 0.079, "brow_w": 0.030,
         "brow_h": 0.118, "arch": 0.012, "mouth_w": 0.145, "lip_up": 0.018, "lip_low": 0.028, "smile": 0.008, "stubble": 0.38}
    f = make_head(s)
    eyes(s, f)
    mouths(s, f)
    hair = rgb("F2B632")
    hair_cap(f, hair, lambda a: 0.30 if math.cos(a) > 0.55 else -0.30)
    bangs(f, hair, -1.0, 5, 0.58)
    silver = rgb("C9D8F2")
    blue = rgb("2F5FD0")
    hair_cap(f, lambda co: silver.copy(), lambda a: 0.335 if math.cos(a) > 0.45 else -0.05 if math.cos(a) > 0.1 else -0.34, 1.19)
    groups["head"][-1].data.color_attributes.active_color.data
    for d in groups["head"][-1].data.uv_layers.active.data:
        d.uv = (METAL, 1.0)
    for a in groups["head"][-1].data.color_attributes.active_color.data:
        a.color = (a.color[0], a.color[1], a.color[2], 0.85)
    rim = [on_head(f, a, math.asin((0.335 if math.cos(a) > 0.45 else -0.05 if math.cos(a) > 0.1 else -0.34) / R.z), 1.20) for a in [math.tau * k / 48 for k in range(49)]]
    put("head", paint(tube(rim, 0.032, 10, 1.0, 2), rgb("FFC93C"), METAL, 0.9))
    crest = [on_head(f, 0.0 if t < 0 else math.pi, math.pi / 2 - abs(t), 1.21) for t in (-0.95, -0.5, 0.0, 0.5, 0.95)]
    put("head", paint(tube(crest, 0.040, 10), rgb("FFC93C"), METAL, 0.9))
    top = HEAD + Vector((0, 0.02, 0.72))
    for k in range(9):  # jambul
        x = (k - 4) * 0.022
        lock([top + Vector((x, -0.04, -0.03)), top + Vector((x * 1.8, 0.10, 0.34 - 0.02 * abs(k - 4))), top + Vector((x * 2.6, 0.45, 0.20)), top + Vector((x * 3.2, 0.66, -0.20 + 0.03 * (k % 3)))], 0.085, rgb("F0364A"), flat=0.7)
    for side in (-1, 1):  # sayap helm
        base = HEAD + Vector((side * 0.66, 0.05, 0.12))
        for k in range(3):
            leaf_shape(base, 0.50 - 0.10 * k, 0.085, RY(side * (0.45 + 0.42 * k)) @ RX(-0.15), "FFF6DC" if k != 1 else "FFC93C")
        gem("head", base, 0.065, "35D6FF")
    gem("head", on_head(f, 0.0, math.asin(0.46 / R.z), 1.23), 0.070, "FF3F6C")
    torso(s, silver, 1.10, lambda co: blue if abs(co.x) < 0.21 and co.y < 0 and co.z < 1.86 else silver)
    for o in groups["body"][-1:]:
        for i, d in enumerate(o.data.color_attributes.active_color.data):
            d.color = (d.color[0], d.color[1], d.color[2], 0.75)
    for side in (-1, 1):
        trim([(side * 0.215, front(z, 1.10) - 0.018, z) for z in (0.55, 1.02, 1.40, 1.68, 1.86)], "FFC93C", 0.028)
        base = Vector((side * 0.60, 0.0, 1.93))
        for k in range(3):
            o = ell(base + Vector((side * 0.06 * k, 0, -0.10 * k)), (0.26 - 0.03 * k, 0.28 - 0.03 * k, 0.13), 4, RY(side * 0.35))
            put("arm" + ("L" if side < 0 else "R"), paint(o, silver, METAL, 0.85, 0.0, 0.3))
            put("arm" + ("L" if side < 0 else "R"), paint(torus(base + Vector((side * 0.06 * k, 0, -0.10 * k - 0.02)), 0.25 - 0.03 * k, 0.022, RY(side * 0.35), 1.05), rgb("FFC93C"), METAL, 0.9))
        gem("arm" + ("L" if side < 0 else "R"), base + Vector((side * 0.03, -0.285, 0.0)), 0.060, "35D6FF")
    put("body", paint(star((0, front(1.55, 1.10) - 0.035, 1.55), 0.17, 0.04, 8, 0.55), rgb("FFC93C"), METAL, 0.9))
    gem("body", Vector((0, front(1.55, 1.10) - 0.07, 1.55)), 0.060, "FF3F6C")
    belt("8A4A24", wide=1.10)
    collar("FFC93C", 1.98, 0.80, 12, 0.03, METAL)
    cape("F0364A", "B81E44", 1.10)
    arms(s, "C9D8F2", cuff="FFC93C", glove="6E86C8", wide=1.12, kind=METAL)


def witch():
    """Penyihir bintang: topi lebar melengkung berbulan, rambut ungu ikal."""
    s = {"skin": "F4C8B8", "iris": "8A34C8", "brow": "5A2070", "girl": True, "lip": "A8285E",
         # penyihir: wajah panjang tirus, tulang pipi tinggi, hidung tipis bengkok, mata sipit naik
         "r": (0.49, 0.51, 0.62), "jaw": 0.40, "bone": 0.09, "hollow": 0.11, "chin": 0.105, "chin_out": 0.055,
         "nose": 0.125, "nose_w": 0.026, "tip": 0.038, "alae": 0.042, "hook": 0.038, "nose_z": -0.205, "eye_r": 0.084,
         "eye_tilt": 0.24, "lid_low": 0.48, "brow_w": 0.015, "arch": 0.050, "brow_h": 0.150, "mouth_w": 0.125,
         "lip_up": 0.022, "lip_low": 0.032, "smile": 0.006}
    f = make_head(s)
    eyes(s, f)
    mouths(s, f)
    hair = rgb("B452E8")
    hair_cap(f, hair, lambda a: 0.33 if math.cos(a) > 0.6 else -0.20 if math.cos(a) > 0.0 else -0.40)
    bangs(f, hair, 1.0, 6, 0.56)
    long_hair(f, hair, 0.85, 14, 0.10, 0.20, 0.125)
    base = HEAD + Vector((0, 0.03, 0.37))
    tilt = RX(-0.20) @ RY(-0.06)
    brim = grid(14, 80, lambda u, v: base + tilt @ Vector((math.sin(v * math.tau) * (0.50 + 0.55 * u), -math.cos(v * math.tau) * (0.50 + 0.55 * u), 0.035 * u + 0.07 * u * u * math.sin(v * math.tau * 3 + 0.6))), wrap=True, thick=0.04)
    night = rgb("4B2BB8")
    put("head", paint(brim, night, CLOTH, 0.15, 0.0, 0.0))
    cone = [base + tilt @ Vector(p) for p in ((0, 0, 0.0), (0.0, 0.02, 0.36), (0.08, 0.08, 0.72), (0.30, 0.16, 0.90), (0.55, 0.20, 0.80))]
    put("head", paint(tube(cone, [0.52, 0.37, 0.21, 0.11, 0.01], 40, 1.0, 10), night, CLOTH, 0.15, 0.0, 0.5))
    trim([base + tilt @ Vector((math.sin(a) * 1.05, -math.cos(a) * 1.05, 0.035 + 0.07 * math.sin(a * 3 + 0.6))) for a in [math.tau * k / 80 for k in range(81)]], "FFC93C", 0.024, "head")
    put("head", paint(torus(base + tilt @ Vector((0, 0, 0.10)), 0.485, 0.062, tilt), rgb("FF4FA0"), CLOTH, 0.3))
    moon = [(math.cos(a) * 0.14, math.sin(a) * 0.14) for a in [math.radians(60 + 240 * k / 16) for k in range(17)]]
    moon += [(0.055 + math.cos(a) * 0.105, math.sin(a) * 0.105) for a in [math.radians(260 - 160 * k / 12) for k in range(13)]]
    put("head", paint(prism(base + tilt @ Vector((-0.04, -0.52, 0.20)), moon, 0.05, tilt), rgb("FFE45C"), METAL, 0.9, 0.3))
    for p, r in (((0.25, -0.40, 0.36), 0.065), ((-0.24, -0.33, 0.52), 0.045), ((0.12, -0.22, 0.66), 0.038)):
        put("head", paint(star(base + tilt @ Vector(p), r), rgb("FFE45C"), METAL, 0.9, 0.5))
    end = cone[-1]
    put("head", paint(tube([end, end + Vector((0.03, 0, -0.14))], 0.008, 6), rgb("FFC93C"), METAL, 0.9))
    put("head", paint(star(end + Vector((0.03, 0, -0.22)), 0.11, 0.05), rgb("FFE45C"), METAL, 0.9, 0.6))
    torso(s, rgb("7A3FD6"), 0.94, lambda co: mix(rgb("3A2AA8"), rgb("9A4FE8"), (co.z - 0.4) / 1.5))
    for i, (x, z) in enumerate(((-0.22, 1.30), (0.24, 1.48), (-0.10, 0.72), (0.18, 0.84), (0.05, 1.22))):
        put("body", paint(star((x, front(z, 0.94) - 0.012 + abs(x) * 0.18, z), 0.05 + 0.012 * (i % 2)), rgb("FFE45C"), METAL, 0.9, 0.3))
    collar("FF4FA0", 1.96, 1.05, 9, 0.16)
    gem("body", Vector((0, front(1.84, 1.05) - 0.14, 1.84)), 0.085, "3FF0C8")
    belt("FFC93C", "FF4FA0", 0.95)
    cape("FF4FA0", "3A2496", 1.0)
    arms(s, "7A3FD6", cuff="FFC93C", wide=0.94)


def goblin():
    """Saudagar goblin: telinga besar, kacamata tempur, ransel penuh ramuan."""
    s = {"skin": "84C440", "iris": "F0A000", "brow": "2E5E20", "blush": "D07A3A", "lip": "4A7A2E",
         # saudagar goblin: kepala lebar pendek, hidung panjang berkutil, mulut selebar pipi, dagu lancip
         "r": (0.57, 0.52, 0.53), "jaw": 0.36, "chin": 0.085, "chin_out": 0.070, "bone": 0.11, "hollow": 0.08, "ridge": 0.070,
         "nose": 0.205, "nose_w": 0.050, "tip": 0.072, "alae": 0.075, "hook": 0.030, "nose_z": -0.185, "eye_r": 0.092,
         "ex": 0.205, "eye_tilt": 0.18, "brow_w": 0.032, "brow_h": 0.122, "arch": 0.010, "mouth_w": 0.215, "mouth_z": -0.340,
         "lip_up": 0.016, "lip_low": 0.026, "smile": 0.050, "ears": 0.0, "wrinkle": 0.45}
    f = make_head(s)
    eyes(s, f)
    mouths(s, f)
    skin = rgb(s["skin"])
    for x, z, k in ((0.055, -0.135, 0.022), (-0.31, -0.20, 0.018), (0.22, -0.43, 0.014)):
        put("head", paint(ell(f.at(x, z, 0.012 if abs(x) > 0.1 else 0.11), k, 3), skin * 0.72, SKIN, 0.1))
    for side in (-1, 1):
        pts = [HEAD + Vector((side * 0.54, 0.02, -0.02)), HEAD + Vector((side * 0.84, 0.04, 0.10)), HEAD + Vector((side * 1.10, 0.08, 0.26))]
        put("head", paint(tube(pts, [0.19, 0.14, 0.005], 20, 0.35), skin, SKIN, 0.15))
        inner = [p + Vector((0, -0.055, 0.0)) for p in pts]
        put("head", paint(tube(inner, [0.09, 0.07, 0.003], 14, 0.25), rgb("FF9E8A"), SKIN, 0.15))
        fang = f.at(side * 0.105, -0.360, 0.022)
        put("head", paint(tube([fang, fang + Vector((side * 0.008, -0.015, 0.045)), fang + Vector((side * 0.018, -0.012, 0.085))], [0.026, 0.017, 0.001], 10), rgb("FFF4D8"), GLASS, 0.7, 0.2))
    put("head", paint(torus(HEAD + Vector((0.86, 0.02, -0.02)), 0.085, 0.020, RX(math.pi / 2)), rgb("FFC93C"), METAL, 0.95))
    for k in range(11):
        a = (k - 5) * 0.09
        lock([on_head(f, a, 1.30, 1.0), on_head(f, a * 1.3, 1.45, 1.30), on_head(f, math.pi + a, 1.10 - 0.03 * abs(k - 5), 1.36)], 0.075, rgb("FF6A2A"), flat=0.7)
    # kacamata di dahi
    band = [on_head(f, a, 0.60 + 0.10 * math.cos(a), 1.05) for a in [math.tau * k / 48 for k in range(49)]]
    put("head", paint(tube(band, 0.040, 10, 1.0, 2), rgb("8A4A24"), PAINT, 0.3))
    for side in (-1, 1):
        c = f.at(side * 0.185, 0.355, 0.075)
        rot = RX(math.pi / 2 - 0.45) @ RY(0)
        put("head", paint(torus(c, 0.125, 0.038, RZ(side * 0.3) @ RX(math.pi / 2 - 0.4)), rgb("D99A3A"), METAL, 0.95))
        put("head", paint(ell(c, (0.115, 0.04, 0.115), 3, RZ(side * 0.3) @ RX(-0.4)), rgb("46E0E8"), GLASS, 0.98, 0.2))
    torso(s, rgb("D9862A"), 0.98, lambda co: rgb("F4A93A") if co.y < 0 and abs(co.x) < 0.15 and co.z > 1.05 else rgb("8A3FA0") if co.z > 1.0 else rgb("5A2E78"))
    for side in (-1, 1):
        trim([(side * 0.16, front(z) - 0.018, z) for z in (1.04, 1.40, 1.68, 1.92)], "FFC93C", 0.026)
        trim([(side * 0.30, front(1.20) + 0.02, 1.10), (side * 0.36, front(1.68) - 0.02, 1.68), (side * 0.34, -0.05, 2.02), (side * 0.30, 0.40, 1.80)], "7A4420", 0.048, "body", PAINT)
    buttons((1.25, 1.48, 1.70))
    belt("7A4420")
    for x, colr in ((-0.28, "FF4F7A"), (0.27, "3FD0F0")):  # botol di sabuk
        c = Vector((x, front(0.90) - 0.05, 0.86))
        put("body", paint(ell(c, 0.085, 3), rgb(colr), GLASS, 0.95, 0.25))
        put("body", paint(tube([c + Vector((0, 0, 0.06)), c + Vector((0, 0, 0.15))], 0.032, 10), rgb("D9B27A"), WOOD, 0.2))
    # ransel
    put("body", paint(ell((0, 0.52, 1.60), (0.62, 0.34, 0.60), 5), rgb("B4602A"), CLOTH, 0.1, 0.0, 0.4))
    put("body", paint(tube([(-0.62, 0.55, 2.20), (0.0, 0.55, 2.28), (0.62, 0.55, 2.20)], 0.14, 18), rgb("3FAF8A"), CLOTH, 0.1))
    for x, z, colr, h in ((-0.72, 2.05, "FF4F7A", 0.0), (0.72, 1.98, "FFD83A", 0.1), (-0.66, 1.50, "3FD0F0", 0.05)):
        c = Vector((x, 0.38, z))
        put("body", paint(ell(c, 0.16, 4), rgb(colr), GLASS, 0.95, 0.3))
        put("body", paint(tube([c + Vector((0, 0, 0.12)), c + Vector((0, 0, 0.27))], 0.055, 12), rgb(colr), GLASS, 0.9, 0.2))
        put("body", paint(ell(c + Vector((0, 0, 0.30)), (0.07, 0.07, 0.055), 3), rgb("D9B27A"), WOOD, 0.2))
    arms(s, "8A3FA0", cuff="FFC93C", wide=0.98)


def granny():
    """Nenek peri: sanggul perak, topi jamur, sayap kupu-kupu, selendang rajut."""
    s = {"skin": "F2BCA4", "iris": "8A5020", "brow": "A89CC0", "girl": True, "lip": "B85C6C", "lash": "7A5A70",
         # nenek: wajah bulat bergelambir, hidung bulat besar, mata kecil turun, keriput
         "r": (0.55, 0.51, 0.56), "jaw": 0.08, "cheek": 0.15, "chin": 0.025, "nose": 0.092, "nose_w": 0.040, "tip": 0.074,
         "alae": 0.066, "nose_z": -0.200, "eye_r": 0.072, "eye_tilt": -0.16, "lid_low": 0.45, "brow_w": 0.015,
         "arch": 0.022, "mouth_w": 0.128, "lip_up": 0.014, "lip_low": 0.022, "smile": 0.022, "wrinkle": 1.0}
    f = make_head(s)
    eyes(s, f)
    mouths(s, f)
    hair = rgb("D6CCF5")
    hair_cap(f, hair, lambda a: 0.31 if math.cos(a) > 0.6 else -0.22 if math.cos(a) > 0.0 else -0.36)
    for side in (-1, 1):
        for k in range(3):
            lock([on_head(f, side * 0.1, 1.15, 1.07), on_head(f, side * (0.55 + 0.25 * k), 0.82 - 0.08 * k, 1.13), on_head(f, side * (1.15 + 0.18 * k), 0.20 - 0.18 * k, 1.11)], 0.12, hair)
    bun = HEAD + Vector((0, 0.16, 0.66))
    put("head", paint(ell(bun, (0.28, 0.27, 0.22), 5), hair, HAIR, 0.45, 0.0, 0.3))
    for k in range(3):
        put("head", paint(torus(bun + Vector((0, 0, -0.07 + 0.08 * k)), 0.255 - 0.035 * k, 0.040, RY(0.25 * (k - 1))), hair * 0.93, HAIR, 0.45))
    cap_at = bun + Vector((0.20, -0.06, 0.17))  # topi jamur mini
    put("head", paint(tube([cap_at + Vector((0, 0, -0.14)), cap_at], [0.075, 0.06], 14), rgb("FFF2DC"), PAINT, 0.2))
    mush = lathe([(0.01, -0.02), (0.22, -0.035), (0.23, 0.035), (0.15, 0.14), (0.01, 0.18)], 40, cap_at)
    put("head", paint(mush, rgb("F0364A"), PAINT, 0.55, 0.1))
    for a, h, r in ((0.0, 0.10, 0.05), (1.9, 0.07, 0.04), (-1.7, 0.08, 0.042), (0.6, 0.165, 0.035)):
        rr = 0.19 if h < 0.15 else 0.07
        put("head", paint(ell(cap_at + Vector((math.sin(a) * rr, -math.cos(a) * rr, h)), (r, r * 0.6, r), 3), rgb("FFFFFF"), PAINT, 0.3))
    for side in (-1, 1):  # kacamata bulat
        c = f.at(side * EX, EZ - 0.02, 0.100)
        put("head", paint(torus(c, 0.130, 0.010, RX(math.pi / 2)), rgb("FFC93C"), METAL, 0.95))
    trim([f.at(-0.07, -0.01, 0.12), f.at(0.0, 0.015, 0.13), f.at(0.07, -0.01, 0.12)], "FFC93C", 0.009, "head")
    torso(s, rgb("E8649A"), 1.02, lambda co: rgb("FFF2DC") if co.y < -0.1 and abs(co.x) < 0.22 and co.z < 1.42 else rgb("E8649A"))
    for k in range(9):
        a = math.radians(-64 + 16 * k)
        put("body", paint(ell((math.sin(a) * 0.53, -math.cos(a) * 0.53 * 0.78, 0.52), (0.055, 0.035, 0.055), 3), rgb("FFE45C"), PAINT, 0.4))
    collar("3FC8B8", 1.95, 1.18, 8, 0.22)
    gem("body", Vector((0, front(1.82, 1.1) - 0.17, 1.80)), 0.085, "FF3F6C")
    belt("8A4A9E", "FFC93C", 1.02)
    wings("FF9AD8", "B452E8", 1.65, 1.05)
    arms(s, "E8649A", cuff="FFF2DC", puff=True, wide=1.02)


def dragon():
    """Naga muda: tanduk emas, sirip pipi, sayap membran, perut bersisik."""
    s = {"skin": "20C9B0", "belly": "FFE7A6", "iris": "FF8A00", "brow": "0E7A72", "slit": True, "scales": True, "hairs": False,
         "r": (0.56, 0.54, 0.57), "jaw": 0.12, "nose": 0.0, "snout": 0.26, "cheek": 0.10, "mouth_z": -0.320, "mouth_w": 0.215,
         "lip": "0F8070", "blush": "20C9B0", "brow_w": 0.036, "eye_r": 0.098, "ex": 0.230, "ridge": 0.070, "eye_tilt": 0.20,
         "lip_up": 0.016, "lip_low": 0.022, "ears": 0.0}
    f = make_head(s)
    eyes(s, f)
    mouths(s, f)
    teal = rgb(s["skin"])
    for side in (-1, 1):
        horn = [HEAD + Vector(p) for p in ((side * 0.30, 0.02, 0.44), (side * 0.48, 0.10, 0.70), (side * 0.52, 0.26, 0.92), (side * 0.42, 0.44, 1.02))]
        put("head", paint(tube(horn, [0.13, 0.095, 0.052, 0.004], 18, 1.0, 10), lambda co: mix(rgb("FFB52E"), rgb("FFF6D0"), (co.z - HEAD.z - 0.5) / 0.5) * (0.90 if math.sin(co.z * 55) > 0.5 else 1.0), PAINT, 0.6, 0.05, 0.0))
        for k in range(3):
            base = HEAD + Vector((side * 0.52, 0.08, -0.04 - 0.12 * k))
            leaf_shape(base, 0.42 - 0.07 * k, 0.085, RY(side * (1.05 + 0.38 * k)) @ RX(-0.2), "FF6FA0")
        put("head", paint(ell(f.at(side * 0.075, -0.175, 0.004), (0.026, 0.02, 0.018), 3), rgb("0A5A52"), PAINT, 0.3))
        fang = f.at(side * 0.14, -0.325, 0.016)
        put("head", paint(tube([fang, fang + Vector((0, -0.01, -0.075))], [0.026, 0.001], 10), rgb("FFF8E0"), GLASS, 0.7, 0.25))
    for k in range(5):
        el = 1.45 - 0.0 * k
        base = on_head(f, 0.0 if k == 0 else math.pi, 1.45 if k == 0 else 1.55 - 0.36 * k, 0.98)
        out = (base - HEAD).normalized()
        put("head", paint(tube([base, base + out * 0.13 + Vector((0, 0.04, 0.02)), base + out * 0.21 + Vector((0, 0.11, 0.0))], [0.085 - 0.008 * k, 0.045, 0.002], 12, 0.45), rgb("FF6FA0"), PAINT, 0.4))
    torso(s, teal, 1.06, lambda co: rgb("FFE7A6") * (0.86 if (co.z * 8.5) % 1.0 < 0.14 else 1.0) if co.y < -0.08 and abs(co.x) < 0.27 else teal)
    for d in groups["body"][-1].data.uv_layers.active.data:
        d.uv = (PAINT, 1.0)
    collar("FFC93C", 1.96, 0.95, 10, 0.10, METAL)
    gem("body", Vector((0, front(1.82, 1.06) - 0.10, 1.82)), 0.085, "FF3F6C")
    for side in (-1, 1):  # sayap membran
        root = Vector((side * 0.34, 0.40, 1.62))
        joint = Vector((side * 1.05, 0.58, 2.42))
        tips = [Vector((side * 1.72, 0.62, 2.55)), Vector((side * 1.70, 0.62, 1.85)), Vector((side * 1.32, 0.56, 1.36)), Vector((side * 0.55, 0.44, 1.10))]
        for a, b in zip(tips, tips[1:]):
            o = grid(10, 10, lambda u, v: joint.lerp(a.lerp(b, v), u * (1.0 - 0.17 * math.sin(math.pi * v))), thick=0.016)
            put("body", paint(o, lambda co: mix(rgb("B452E8"), rgb("FF8AC0"), (co - joint).length / 0.9), PAINT, 0.45, 0.12, 0.0))
        put("body", paint(tube([root, joint, tips[0]], [0.10, 0.075, 0.008], 14), teal * 0.82, PAINT, 0.4))
        for t in tips[1:3]:
            put("body", paint(tube([joint, t], [0.040, 0.006], 10), teal * 0.82, PAINT, 0.4))
        put("body", paint(tube([joint, joint + Vector((side * 0.02, -0.02, 0.19))], [0.045, 0.002], 10), rgb("FFF6D0"), PAINT, 0.5))
    arms(s, "20C9B0", cuff="FFC93C", wide=1.06, kind=PAINT)


def pirate():
    """Kapten bajak laut langit: topi berbulu, janggut merah, burung beo."""
    s = {"skin": "C4825A", "iris": "1E7488", "brow": "7A2410", "lip": "A85048", "scar": True,
         # kapten: muka lebar tegas, hidung besar patah, alis lebat, bekas luka
         "r": (0.57, 0.53, 0.58), "jaw": 0.07, "chin_w": 0.08, "bone": 0.07, "ridge": 0.075, "nose": 0.135, "nose_w": 0.055,
         "tip": 0.070, "alae": 0.078, "hook": 0.022, "nose_z": -0.190, "eye_r": 0.074, "lid_low": 0.45, "brow_w": 0.038,
         "brow_h": 0.118, "arch": 0.008, "mouth_w": 0.150, "lip_up": 0.018, "lip_low": 0.030, "smile": 0.004,
         "stubble": 0.55, "wrinkle": 0.55}
    f = make_head(s)
    eyes(s, f)
    mouths(s, f)
    hair = rgb("C23C1C")
    hair_cap(f, hair, lambda a: 0.32 if math.cos(a) > 0.6 else -0.18 if math.cos(a) > 0.0 else -0.38)
    long_hair(f, hair, 0.55, 11, 0.07, 0.10, 0.11)
    for k in range(17):  # janggut
        x = -0.40 + 0.05 * k
        z = -0.34 - 0.05 * (1 - (x / 0.4) ** 2) if abs(x) < 0.16 else -0.25 - 0.02 * (k % 2)
        a = f.at(x, z - 0.075, 0.02)
        length = 0.40 - 0.55 * x * x * 2.2
        lock([a, a + Vector((x * 0.10, -0.10, -length * 0.5)), a + Vector((-x * 0.18, -0.06, -length))], 0.085, hair, flat=0.8)
    for side in (-1, 1):  # kumis
        lock([f.at(side * 0.01, -0.262, 0.10), f.at(side * 0.12, -0.285, 0.075), f.at(side * 0.23, -0.310, 0.05), f.at(side * 0.30, -0.270, 0.04)], 0.050, hair, flat=0.8)
    # penutup mata
    c = f.at(EX, EZ, 0.080)
    put("head", paint(ell(c, (0.118, 0.035, 0.105), 4), rgb("2A1A3A"), PAINT, 0.45))
    put("head", paint(star(c + Vector((0, -0.05, 0)), 0.055, 0.02), rgb("FFC93C"), METAL, 0.9))
    trim([f.at(x, z, 0.035) for x, z in ((0.27, 0.07), (0.40, 0.17), (0.50, 0.23))], "2A1A3A", 0.016, "head", PAINT)
    trim([f.at(x, z, 0.04) for x, z in ((0.10, 0.08), (-0.10, 0.27), (-0.38, 0.36))], "2A1A3A", 0.016, "head", PAINT)
    base = HEAD + Vector((0, 0.02, 0.40))
    crown = lathe([(0.55, -0.02), (0.54, 0.20), (0.40, 0.36), (0.02, 0.40)], 56, base)
    navy = rgb("273C9E")
    put("head", paint(crown, navy, CLOTH, 0.2))
    brim_z = lambda a: 0.05 + 0.30 * max(0.0, math.cos(3 * a + math.pi)) ** 0.7
    brim = grid(12, 90, lambda u, v: base + Vector((math.sin(v * math.tau) * (0.52 + 0.46 * u), -math.cos(v * math.tau) * (0.52 + 0.46 * u), brim_z(v * math.tau) * u * u)), wrap=True, thick=0.045)
    put("head", paint(brim, navy, CLOTH, 0.2, 0.0, 0.3))
    trim([base + Vector((math.sin(a) * 0.985, -math.cos(a) * 0.985, brim_z(a))) for a in [math.tau * k / 90 for k in range(91)]], "FFC93C", 0.028, "head")
    put("head", paint(ell(base + Vector((0, -0.57, 0.22)), (0.10, 0.05, 0.095), 3), rgb("FFF4E0"), PAINT, 0.3))
    for side in (-1, 1):
        put("head", paint(ell(base + Vector((side * 0.037, -0.62, 0.23)), 0.024, 2), rgb("2A1A3A")))
        trim([base + Vector((side * -0.13, -0.56, 0.12)), base + Vector((side * 0.13, -0.58, 0.06))], "FFF4E0", 0.020, "head", PAINT)
    q = base + Vector((0.42, 0.20, 0.30))
    for k, colr in enumerate(("F0364A", "FF9A2A", "FFD83A")):
        leaf_shape(q + Vector((0.02 * k, 0.05 * k, 0)), 0.75 - 0.12 * k, 0.13, RY(0.35 + 0.35 * k) @ RX(-0.25), colr)
    coat = rgb("E0314A")
    torso(s, coat, 1.10, lambda co: rgb("FFF4E0") if co.y < 0 and abs(co.x) < (co.z - 1.0) * 0.22 and co.z < 2.0 else coat)
    for side in (-1, 1):
        trim([(side * max(0.02, (z - 1.0) * 0.22), front(z, 1.10) - 0.028, z) for z in (1.08, 1.30, 1.55, 1.75, 1.92)], "FFC93C", 0.038)
        buttons((1.22, 1.45, 1.68), x=side * 0.30, wide=1.10)
        ep = Vector((side * 0.62, 0, 1.99))
        arm = "armL" if side < 0 else "armR"
        put(arm, paint(ell(ep, (0.23, 0.24, 0.09), 4, RY(side * 0.3)), rgb("FFC93C"), METAL, 0.9))
        for k in range(11):
            a = math.radians(-90 + 18 * k)
            p = ep + Vector((side * math.cos(a) * 0.21, math.sin(a) * 0.22, -0.04 - side * 0 ))
            put(arm, paint(tube([p, p + Vector((side * 0.03, 0, -0.15))], [0.024, 0.018], 8), rgb("FFC93C"), METAL, 0.85))
    belt("5A2E1E", wide=1.10)
    collar("FFF4E0", 1.97, 0.80, 8, 0.10)
    cape("3FC8B8", "273C9E", 1.12)
    arms(s, "E0314A", cuff="FFF4E0", wide=1.12)
    # burung beo di bahu kiri
    b = Vector((-0.86, -0.02, 2.30))
    put("body", paint(fuse([ell(b, (0.14, 0.15, 0.19), 3), ell(b + Vector((0, -0.04, 0.20)), 0.13, 3)], 0.016, 3, 2600), lambda co: rgb("2FCB5A") if co.z < b.z + 0.12 else rgb("FFD83A"), PAINT, 0.3))
    for side in (-1, 1):
        put("body", paint(ell(b + Vector((side * 0.065, -0.15, 0.24)), 0.032, 3), rgb("1A0E20"), GLASS, 0.9))
        put("body", paint(ell(b + Vector((side * 0.058, -0.182, 0.252)), 0.010, 2), rgb("FFFFFF"), PAINT, 0.5, 0.9))
        leaf_shape(b + Vector((side * 0.13, 0, 0.08)), 0.34, 0.085, RY(math.pi - side * 0.25), "2F8AE0", "body")
    put("body", paint(tube([b + Vector((0, -0.15, 0.20)), b + Vector((0, -0.24, 0.18)), b + Vector((0, -0.23, 0.10))], [0.055, 0.035, 0.002], 10), rgb("FF8A1E"), PAINT, 0.6))
    for k, colr in enumerate(("F0364A", "2F8AE0", "F0364A")):
        leaf_shape(b + Vector(((k - 1) * 0.05, 0.08, -0.10)), 0.38, 0.055, RY(math.pi + (k - 1) * 0.2) @ RX(-0.3), colr, "body")


def robot():
    """Golem jam kuningan: inti rune menyala, roda gigi, antena kristal."""
    s = {"skin": "E0A44C", "iris": "20E8FF", "brow": "7A3E18", "sclera": "1E2450", "hairs": False, "lash": "7A3E18", "blush": "E08A40",
         "lip": "8A4820", "r": (0.53, 0.51, 0.58), "jaw": 0.04, "chin_w": 0.16, "bone": 0.0, "nose": 0.0, "ridge": 0.050,
         "socket": 0.075, "eye_r": 0.100, "ex": 0.200, "brow_w": 0.028, "arch": 0.0, "mouth_w": 0.150, "lip_up": 0.014,
         "lip_low": 0.018, "smile": 0.0, "ears": 0.0, "mouth_z": -0.320}
    f = make_head(s)
    for d in groups["head"]:
        for u in d.data.uv_layers.active.data:
            u.uv = (METAL, 1.0)
        for a in d.data.color_attributes.active_color.data:
            a.color = (a.color[0], a.color[1], a.color[2], 0.7)
    eyes(s, f)
    mouths(s, f)
    brass, copper = rgb("F0B45A"), rgb("C8622E")
    put("head", paint(tube([f.at(0, 0.075, 0.012), f.at(0, -0.08, 0.050), f.at(0, -0.19, 0.085)], [0.022, 0.034, 0.052], 4, 0.8, 1), copper, METAL, 0.9))
    for side in (-1, 1):
        seam = [f.at(side * x, z, 0.008) for x, z in ((EX, -0.125), (EX + 0.035, -0.22), (0.20, -0.34), (0.11, -0.47))]
        put("head", paint(tube(seam, 0.0085, 8), rgb("6A3414"), METAL, 0.6))
        for x, z in ((0.33, -0.10), (0.30, -0.27), (0.17, 0.27)):
            put("head", paint(ell(f.at(side * x, z, 0.012), 0.024, 2), rgb("FFE08A"), METAL, 0.95))
        put("head", paint(tube([f.at(side * 0.03, 0.22, 0.008), f.at(side * 0.19, 0.23, 0.008), f.at(side * 0.38, 0.17, 0.008)], 0.007, 8), rgb("6A3414"), METAL, 0.6))
    for k in range(-2, 3):  # kisi di dagu
        put("head", paint(tube([f.at(k * 0.040, -0.425, 0.010), f.at(k * 0.040, -0.495, 0.010)], 0.008, 6), rgb("6A3414"), METAL, 0.6))
    for t in (0.62, -0.62):  # sambungan pelat
        trim([on_head(f, a, math.asin(t), 1.012) for a in [math.tau * k / 56 for k in range(57)]], "A85A24", 0.014, "head")
    for k in range(9):
        a = math.radians(-60 + 15 * k)
        put("head", paint(ell(on_head(f, a, math.asin(0.62), 1.03), 0.026, 2), rgb("FFE08A"), METAL, 0.95))
    for side in (-1, 1):
        c = HEAD + Vector((side * 0.60, 0.02, -0.02))
        rot = RY(math.pi / 2)
        gear = []
        for i in range(32):
            a = math.tau * (i + 0.5) / 32
            r = 0.24 if i % 4 < 2 else 0.18
            gear.append((math.cos(a) * r, math.sin(a) * r))
        put("head", paint(prism(c, gear, 0.09, RZ(math.pi / 2)), copper, METAL, 0.85))
        put("head", paint(ell(c + Vector((side * 0.06, 0, 0)), (0.06, 0.11, 0.11), 3), rgb("35E8FF"), GLASS, 0.95, 0.7))
    stem = HEAD + Vector((0, 0.02, 0.55))
    put("head", paint(tube([stem, stem + Vector((0, 0, 0.22))], [0.055, 0.035], 14), copper, METAL, 0.85))
    for k in range(3):
        put("head", paint(torus(stem + Vector((0, 0, 0.05 + 0.055 * k)), 0.062 - 0.008 * k, 0.014), rgb("FFE08A"), METAL, 0.95))
    crystal = stem + Vector((0, 0, 0.40))
    put("head", paint(ell(crystal, (0.11, 0.11, 0.19), 1), rgb("FF4FD0"), GLASS, 0.98, 0.6, 0.6))
    for p in groups["head"][-1].data.polygons:
        p.use_smooth = False
    torso(s, brass, 1.06, lambda co: copper if co.z < 1.0 else brass)
    for d in groups["body"][-1].data.uv_layers.active.data:
        d.uv = (METAL, 1.0)
    for a in groups["body"][-1].data.color_attributes.active_color.data:
        a.color = (a.color[0], a.color[1], a.color[2], 0.7)
    for z in (1.02, 1.90):
        belt_r = 0.43 * 1.06 if z < 1.5 else 0.47
        put("body", paint(torus((0, 0, z), belt_r, 0.05, depth=0.79), copper, METAL, 0.85))
    cc = Vector((0, front(1.52, 1.06) - 0.03, 1.52))
    put("body", paint(torus(cc, 0.22, 0.055, RX(math.pi / 2)), rgb("FFE08A"), METAL, 0.95))
    put("body", paint(ell(cc + Vector((0, 0.01, 0)), (0.20, 0.075, 0.20), 4), rgb("35E8FF"), GLASS, 0.98, 0.6))
    put("body", paint(star(cc + Vector((0, -0.085, 0)), 0.10, 0.02, 4, 0.30), rgb("FFFFFF"), PAINT, 0.8, 1.0))
    for k in range(8):
        a = math.tau * k / 8
        put("body", paint(ell(cc + Vector((math.cos(a) * 0.30, -0.01 + 0.04 * abs(math.cos(a)), math.sin(a) * 0.30)), 0.028, 2), rgb("FFE08A"), METAL, 0.95))
    for x, colr in ((-0.22, "FF4F6A"), (0.0, "FFD83A"), (0.22, "4FE06A")):
        put("body", paint(ell((x, front(1.16, 1.06) - 0.02, 1.16), (0.055, 0.035, 0.055), 3), rgb(colr), GLASS, 0.95, 0.7))
    for side in (-1, 1):  # pipa uap
        trim([(side * 0.30, 0.34, 1.60), (side * 0.56, 0.44, 1.90), (side * 0.58, 0.44, 2.45)], "C8622E", 0.085)
        put("body", paint(torus((side * 0.58, 0.44, 2.45), 0.095, 0.030), rgb("FFE08A"), METAL, 0.95))
    collar("C8622E", 1.96, 0.85, 14, 0.02, METAL)
    arms(s, "F0B45A", cuff="35E8FF", glove="C8622E", puff=True, wide=1.08, kind=METAL)


def ghost():
    """Hantu mungil bermahkota lilin biru, membawa api arwah."""
    s = {"skin": "D4F2FF", "iris": "3A48C8", "brow": "6A8AD0", "girl": True, "blush": "F09AD0", "lip": "6A78C0",
         "lash": "33337A", "glow": 0.34, "r": (0.53, 0.50, 0.55), "jaw": 0.20, "cheek": 0.10, "chin": 0.020, "nose": 0.045,
         "nose_w": 0.024, "tip": 0.036, "alae": 0.036, "nose_z": -0.170, "eye_r": 0.108, "ex": 0.195, "eye_tilt": -0.10,
         "brow_w": 0.014, "arch": 0.040, "brow_h": 0.160, "mouth_w": 0.100, "mouth_z": -0.310, "lip_up": 0.018,
         "lip_low": 0.028, "ears": 0.0, "ridge": 0.0, "socket": 0.045}
    f = make_head(s)
    eyes(s, f)
    mouths(s, f)
    pale = rgb("D4F2FF")
    swirl = [HEAD + Vector(p) for p in ((0, 0.02, 0.45), (0.0, 0.0, 0.74), (0.10, -0.02, 0.93), (0.28, -0.02, 0.95), (0.33, -0.02, 0.82))]
    put("head", paint(tube(swirl, [0.27, 0.15, 0.085, 0.045, 0.004], 24, 1.0, 10), lambda co: mix(pale, rgb("8AB0FF"), (co.z - HEAD.z - 0.6) / 0.4), PAINT, 0.4, 0.5))
    bow = HEAD + Vector((-0.34, -0.30, 0.40))
    for side in (-1, 1):
        put("head", paint(ell(bow + Vector((side * 0.11, 0, side * 0.04)), (0.12, 0.06, 0.085), 3, RY(-side * 0.4)), rgb("FF6FC0"), CLOTH, 0.3, 0.15))
    put("head", paint(ell(bow, 0.055, 3), rgb("FFD83A"), METAL, 0.9, 0.3))
    body = lathe([(0.10, 0.20), (0.62, 0.30), (0.52, 0.62), (0.42, 1.05), (0.46, 1.45), (0.50, 1.70), (0.42, 1.92), (0.25, 2.03), (0.05, 2.07)], 96, depth=0.80, fold=0.14, folds=9)
    put("body", paint(body, lambda co: mix(rgb("9A8AFF"), pale, (co.z - 0.4) / 1.3), PAINT, 0.35, 0.40, 0.1))
    collar("9AB8FF", 1.96, 1.0, 9, 0.18, PAINT)
    gem("body", Vector((0, front(1.85, 1.0) - 0.13, 1.83)), 0.085, "FF6FC0")
    arms(s, "D4F2FF", wide=0.98, kind=PAINT)
    for x, y, z, k in ((-1.08, 0.1, 1.95, 1.0), (1.10, 0.0, 2.45, 0.8), (1.02, 0.15, 1.35, 0.6)):
        c = Vector((x, y, z))
        put("body", paint(ell(c, 0.12 * k, 3), rgb("7AE8FF"), GLASS, 0.6, 0.85))
        put("body", paint(tube([c + Vector((0, 0, 0.07 * k)), c + Vector((0.05 * k, 0, 0.22 * k)), c + Vector((-0.01, 0, 0.34 * k))], [0.085 * k, 0.045 * k, 0.002], 12), rgb("B8A0FF"), PAINT, 0.4, 0.8))
        for side in (-1, 1):
            put("body", paint(ell(c + Vector((side * 0.038 * k, -0.115 * k, 0.01)), 0.018 * k, 2), rgb("22306A")))


def princess():
    """Putri peri: rambut emas panjang, tiara kristal, gaun kelopak, sayap bening."""
    s = {"skin": "FAC8AE", "iris": "1884C8", "brow": "B8781E", "girl": True, "lip": "D84A70",
         # putri: wajah oval halus, hidung kecil lurus, mata besar, bibir penuh
         "r": (0.50, 0.50, 0.59), "jaw": 0.32, "chin": 0.055, "bone": 0.05, "nose": 0.066, "nose_w": 0.024, "tip": 0.036,
         "alae": 0.040, "nose_z": -0.180, "eye_r": 0.100, "ex": 0.188, "eye_tilt": 0.08, "brow_w": 0.015, "arch": 0.042,
         "brow_h": 0.152, "mouth_w": 0.118, "lip_up": 0.032, "lip_low": 0.046, "smile": 0.022, "ridge": 0.010}
    f = make_head(s)
    eyes(s, f)
    mouths(s, f)
    hair = rgb("FFCB45")
    hair_cap(f, hair, lambda a: 0.34 if math.cos(a) > 0.6 else -0.20 if math.cos(a) > 0.0 else -0.40)
    bangs(f, hair, -1.0, 6, 0.56)
    long_hair(f, hair, 1.10, 15, 0.08, 0.16, 0.13)
    for side in (-1, 1):
        put("head", paint(tube([HEAD + Vector((side * 0.55, -0.02, -0.08)), HEAD + Vector((side * 0.74, 0.0, 0.02)), HEAD + Vector((side * 0.92, 0.04, 0.20))], [0.10, 0.07, 0.003], 14, 0.45), rgb(s["skin"]), SKIN, 0.15))
        gem("head", HEAD + Vector((side * 0.60, -0.08, -0.24)), 0.045, "3FE8D0")
    ring = [on_head(f, a, 0.78 - 0.04 * math.cos(a), 1.14) for a in [math.tau * k / 56 for k in range(57)]]
    put("head", paint(tube(ring, 0.028, 10, 1.0, 2), rgb("FFE08A"), METAL, 0.95))
    for k in range(7):
        a = -1.2 + 0.4 * k
        base = on_head(f, a, 0.78 - 0.04 * math.cos(a), 1.15)
        h = 0.30 - 0.065 * abs(k - 3)
        out = Vector((base.x, base.y - 0.03, 0)).normalized()
        put("head", paint(tube([base, base + Vector((0, 0, h)) + out * 0.03], [0.040, 0.004], 8), rgb("FFE08A"), METAL, 0.95))
        gem("head", base + Vector((0, 0, h)) + out * 0.035, 0.030 + 0.012 * (k == 3), "FF5FB0" if k % 2 else "3FE8FF", "FFE08A")
    gem("head", on_head(f, 0.0, 0.74, 1.19), 0.062, "3FE8FF", "FFE08A")
    pink = rgb("FF86C0")
    torso(s, pink, 0.92, lambda co: mix(rgb("B86AF0"), pink, (co.z - 0.5) / 1.1))
    for layer, (z, n, col) in enumerate(((1.04, 11, "FFB8E0"), (0.86, 13, "C88AFF"))):
        for k in range(n):
            a = math.tau * (k + 0.5 * layer) / n
            r = 0.45 + 0.05 * layer
            leaf_shape(Vector((math.sin(a) * r * 0.93, -math.cos(a) * r * 0.80 * 0.93, z)), 0.50, 0.13, RZ(a) @ RX(math.pi - 0.28), col, "body")
    collar("FFFFFF", 1.95, 0.98, 12, 0.08)
    gem("body", Vector((0, front(1.80, 0.98) - 0.12, 1.80)), 0.090, "3FE8FF", "FFE08A")
    belt("FFE08A", "3FE8FF", 0.93, 1.08)
    wings("8AE8FF", "4AA8F0", 1.72, 1.20)
    arms(s, "FFD6C0", cuff="FFE08A", puff=False, wide=0.92, kind=SKIN)
    for side, arm in ((-1, "armL"), (1, "armR")):
        put(arm, paint(ell((side * 0.50, 0, 1.78), (0.24, 0.23, 0.20), 4), pink, CLOTH, 0.3, 0.0, 0.4))


WHO = {"farmer": farmer, "knight": knight, "witch": witch, "goblin": goblin, "granny": granny, "dragon": dragon,
       "pirate": pirate, "robot": robot, "ghost": ghost, "princess": princess}
PARENT = {"head": "body", "armL": "body", "armR": "body", "elbowL": "armL", "elbowR": "armR"}
for n in ("lidL", "lidR", "browL", "browR", "mouth_idle", "mouth_happy", "mouth_angry"):
    PARENT[n] = "head"
groups_origin = {}


HEAD_K = 0.93  # besar kepala terhadap rancangan awal
NECK_UP = Vector((0.0, 0.0, 2.27))  # poros kepala setelah badan dipanjangkan


def shape_body(p):
    """Pinggang dirampingkan, dada dan bahu dilebarkan, bagian atas badan dipanjangkan."""
    x = p.x * (1.0 - 0.13 * g(p.z, 1.08, 0.28) + 0.09 * g(p.z, 1.78, 0.30))
    z = p.z if p.z < 1.0 else 1.0 + (p.z - 1.0) * 1.12
    return Vector((x, p.y, z))


def shape_head(p):
    return NECK_UP + (p - Vector((0.0, 0.0, NECK))) * HEAD_K


def reshape(objs):
    for name, o in objs.items():
        move = shape_body if name == "body" or name.startswith(("arm", "elbow")) else shape_head
        for v in o.data.vertices:
            v.co = move(v.co)
    for name in list(groups_origin):
        move = shape_body if name == "body" or name.startswith(("arm", "elbow")) else shape_head
        groups_origin[name] = move(groups_origin[name])
    groups_origin["body"] = Vector((0, 0, 0))


def build(who, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups.clear()
    groups_origin.clear()
    groups_origin.update({"body": Vector((0, 0, 0)), "head": Vector((0, 0, NECK))})
    random.seed(who)
    WHO[who]()
    mat = bpy.data.materials.new("p")
    objs = {}
    for name, parts in groups.items():
        for o in parts:
            o.data.materials.clear()
            o.data.materials.append(mat)
        bpy.ops.object.select_all(action="DESELECT")
        for o in parts:
            o.select_set(True)
        bpy.context.view_layer.objects.active = parts[0]
        if len(parts) > 1:
            bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active
        o.name = name
        o.data.name = name
        objs[name] = o
    reshape(objs)
    total = 0
    for name, o in objs.items():
        origin = groups_origin.get(name, groups_origin["head"])
        o.data.transform(Matrix.Translation(-origin))
        total += len(o.data.vertices)
    for name, o in objs.items():
        origin = groups_origin.get(name, groups_origin["head"])
        if name in PARENT:
            o.parent = objs[PARENT[name]]
            o.location = origin - groups_origin.get(PARENT[name], groups_origin["head"])
        else:
            o.location = origin
    bpy.ops.export_scene.gltf(filepath=f"{out}/{who}.glb", export_format="GLB", export_yup=True, export_apply=False,
                              export_animations=False, export_vertex_color="ACTIVE", export_materials="EXPORT")
    print(f"JADI {who}: {total} titik")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    for who in (args[1:] or list(WHO)):
        build(who, args[0])
