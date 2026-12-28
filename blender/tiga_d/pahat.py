"""Perkakas geometri Blender dan data bahan untuk ekspor pelanggan 3D."""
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
groups_origin = {}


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
