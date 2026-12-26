"""Material dan bentuk bersama (diambil dari uji_gaya.py)."""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
random.seed(7)


# ---------------------------------------------------------------- material
def lin(h):
    def f(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16)) for i in (0, 2, 4)) + (1.0,)


def toon(base, shade, light, rim=None):
    m = bpy.data.materials.new(base)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    diff = n.new("ShaderNodeBsdfDiffuse")
    s2r = n.new("ShaderNodeShaderToRGB")
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, lin(shade)
    e[1].position, e[1].color = 0.22, lin(base)
    e.new(0.78).color = lin(light)
    out = n.new("ShaderNodeOutputMaterial")
    em = n.new("ShaderNodeEmission")
    l.new(diff.outputs[0], s2r.inputs[0])
    l.new(s2r.outputs[0], ramp.inputs[0])
    color = ramp.outputs[0]
    if rim:  # garis cahaya tipis di tepi
        lw = n.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.5
        step = n.new("ShaderNodeMath")
        step.operation = "GREATER_THAN"
        step.inputs[1].default_value = 0.72
        mix = n.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        l.new(lw.outputs["Facing"], step.inputs[0])
        l.new(step.outputs[0], mix.inputs[0])
        l.new(color, mix.inputs[6])
        mix.inputs[7].default_value = lin(rim)
        color = mix.outputs[2]
    l.new(color, em.inputs[0])
    l.new(em.outputs[0], out.inputs[0])
    return m


ink = bpy.data.materials.new("ink")
ink.use_nodes = True
ink.use_backface_culling = True
ink.node_tree.nodes.clear()
_e = ink.node_tree.nodes.new("ShaderNodeEmission")
_e.inputs[0].default_value = lin("24162B")
ink.node_tree.links.new(_e.outputs[0], ink.node_tree.nodes.new("ShaderNodeOutputMaterial").inputs[0])

IRON = toon("554D80", "332C55", "7D76AE", rim="9C8FD0")
IRON_D = toon("423A66", "272143", "5D5590")
GOLD = toon("F2B84B", "B46E2A", "FFE59A", rim="FFF0B8")
BREW = toon("5AD1C8", "2F8F94", "B5F5E6")
FOAM = toon("A8F0E2", "5AD1C8", "F0FFFB")
RED = toon("E4586E", "9E2A55", "FF8E9C", rim="FFB0A0")
CREAM = toon("FFF4DC", "C9AC92", "FFFFFF")
GILL = toon("E8C9B0", "A87B7E", "FFE8D4")
GREEN = toon("8ED16A", "4E9160", "C6F29A")
LEAF_D = toon("5FAE5C", "33705A", "8ED16A")
STONE = toon("8C87A8", "5A547C", "B7B3CE")
WOOD = toon("9A633F", "5B3550", "C38A58")
BARK = toon("6E4535", "432740", "94634A")
GLASS = toon("BFE8EC", "7FB4C8", "F4FFFF", rim="FFFFFF")
JUICE = toon("8ED16A", "4E9160", "D4FFA8", rim="E6FFC0")
CORK = toon("C08A54", "83533F", "E2B27A")
FIRE_O = toon("FF9A3C", "FF7A2E", "FFB347")
FIRE_Y = toon("FFE066", "FFC93C", "FFF3A0")


# ---------------------------------------------------------------- bentuk
def finish(o, mat, outline=0.022, smooth=True):
    o.data.materials.clear()
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = smooth
    if outline:
        o.data.materials.append(ink)
        s = o.modifiers.new("outline", "SOLIDIFY")
        s.thickness, s.offset = outline, 1
        s.use_flip_normals, s.material_offset = True, 1
        s.use_even_offset = False
    return o


def obj_from_bm(bm, name, loc=(0, 0, 0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = loc
    sc.collection.objects.link(o)
    return o


def lathe(profile, loc, mat, outline=0.022, steps=64):
    """Putar profil (radius, tinggi) mengelilingi sumbu Z."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r <= 0.0001:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / steps),
                                        r * math.sin(2 * math.pi * i / steps), z))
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
    return finish(obj_from_bm(bm, "lathe", loc), mat, outline)


def tube(points, radius, mat, outline=0.018, taper=None):
    cu = bpy.data.curves.new("tube", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", radius, 6
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for i, (bp, p) in enumerate(zip(sp.bezier_points, points)):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        if taper:
            bp.radius = taper[i]
    o = bpy.data.objects.new("tube", cu)
    sc.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target="MESH")
    return finish(bpy.context.object, mat, outline)


def ball(loc, scale, mat, outline=0.018, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    o = obj_from_bm(bm, "ball", loc)
    o.rotation_euler = rot
    return finish(o, mat, outline)


def on_surface(loc, normal, scale, mat, outline=0.012):
    o = ball(loc, scale, mat, outline)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector(normal).normalized().to_track_quat("Z", "Y")
    return o


def torus(loc, major, minor, mat, outline=0.018, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(location=loc, rotation=rot, major_radius=major,
                                     minor_radius=minor, major_segments=72, minor_segments=16)
    return finish(bpy.context.object, mat, outline)


def prism(points, depth, loc, mat, rot=(0, 0, 0), outline=0.014, bevel=0.02):
    """Bentuk datar 2D (x, z) yang diberi ketebalan."""
    bm = bmesh.new()
    front = [bm.verts.new((x, -depth / 2, z)) for x, z in points]
    back = [bm.verts.new((x, depth / 2, z)) for x, z in points]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    for i in range(len(points)):
        j = (i + 1) % len(points)
        bm.faces.new((front[i], back[i], back[j], front[j]))
    o = obj_from_bm(bm, "prism", loc)
    o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width, b.segments = bevel, 2
    return finish(o, mat, outline, smooth=False)


def star(loc, r, mat, outline=0.012):
    pts = []
    for i in range(8):
        a = math.pi / 2 + i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.28
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    return prism(pts, 0.03, loc, mat, outline=outline, bevel=0)


def setup_render():
    for rot, energy, color in (((45, -40, 0), 3.0, (1.0, 0.95, 0.88)), ((60, 50, 0), 0.6, (0.75, 0.82, 1.0))):
        d = bpy.data.lights.new("sun", "SUN")
        d.energy, d.color, d.use_shadow = energy, color, False
        o = bpy.data.objects.new("sun", d)
        o.rotation_euler = [math.radians(a) for a in rot]
        sc.collection.objects.link(o)
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.film_transparent = True
    sc.eevee.taa_render_samples = 64
    sc.render.dither_intensity = 0.0
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"