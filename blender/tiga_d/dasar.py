"""Bahan bersama untuk model 3D (diekspor ke GLB; warna toon dipasang di Godot menurut nama material)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
random.seed(5)


def mat(name):
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)


def obj(name, bm, material, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    me.materials.append(mat(material))
    for p in me.polygons:
        p.use_smooth = smooth
    return o


def active(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def apply(o, kind, **kw):
    m = o.modifiers.new(kind, kind)
    for k, v in kw.items():
        setattr(m, k, v)
    active(o)
    bpy.ops.object.modifier_apply(modifier=m.name)


def ellipsoid(c, r, material="x", sub=3):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    bmesh.ops.scale(bm, vec=r, verts=bm.verts)
    bmesh.ops.translate(bm, vec=c, verts=bm.verts)
    return obj("e", bm, material)


def chain(points, radii, material="x", step=0.3):
    """Deretan bola rapat sepanjang garis: bahan mentah untuk anggota badan yang meruncing."""
    parts = []
    for (a, ra), (b, rb) in zip(zip(points, radii), zip(points[1:], radii[1:])):
        a, b = Vector(a), Vector(b)
        n = max(1, int((b - a).length / (min(ra, rb) * step)) + 1)
        for i in range(n + 1):
            u = i / n
            r = ra + (rb - ra) * u
            parts.append(ellipsoid(a.lerp(b, u), (r, r, r), material, 2))
    return parts


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    return o


def fuse(objs, name, material, voxel=0.028, smooth=6, faces=4000):
    """Lebur banyak bentuk jadi SATU permukaan mulus (tidak ada sambungan bola)."""
    o = join(objs, name)
    active(o)
    o.data.remesh_voxel_size = voxel
    bpy.ops.object.voxel_remesh()
    if smooth:
        apply(o, "SMOOTH", factor=0.6, iterations=smooth)
    n = len(o.data.polygons)
    if n * 2 > faces:
        apply(o, "DECIMATE", ratio=faces / (n * 2))
    o.data.materials.clear()
    o.data.materials.append(mat(material))
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def lathe(profile, material, steps=48, at=(0, 0, 0), name="l"):
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r <= 1e-4:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(6.28318531 * i / steps), r * math.sin(6.28318531 * i / steps), z))
                          for i in range(steps)])
    for a, b in zip(rings, rings[1:]):
        for i in range(steps):
            j = (i + 1) % steps
            if len(a) == 1:
                bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.translate(bm, vec=at, verts=bm.verts)
    return obj(name, bm, material)


def tube(points, radius, material, taper=None, res=4, name="t"):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", radius, res, 10
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for i, (bp, p) in enumerate(zip(sp.bezier_points, points)):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        if taper:
            bp.radius = taper[i]
    o = bpy.data.objects.new(name, cu)
    sc.collection.objects.link(o)
    active(o)
    bpy.ops.object.convert(target="MESH")
    o = bpy.context.view_layer.objects.active
    o.data.materials.clear()
    o.data.materials.append(mat(material))
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def torus(at, major, minor, material, rot=(0, 0, 0), seg=64):
    bpy.ops.mesh.primitive_torus_add(location=at, rotation=rot, major_radius=major, minor_radius=minor,
                                     major_segments=seg, minor_segments=12)
    o = bpy.context.object
    active(o)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.data.materials.append(mat(material))
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def slab(size, at, material, bevel=0.04, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    o = obj("s", bm, material)
    if bevel:
        apply(o, "BEVEL", width=bevel, segments=3)
    o.data.transform(Matrix.Translation(at) @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X") @ Matrix.Rotation(rot[2], 4, "Z"))
    return o


def export(path, animated=False):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_apply=False,
                              export_animations=animated, export_animation_mode="NLA_TRACKS",
                              export_skins=animated, export_optimize_animation_size=False)
