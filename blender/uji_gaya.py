"""Uji gaya Potion Panic: kuali, jamur, botol R01 (stylized toon detail).
blender --background --factory-startup --python uji_gaya.py -- <folder_hasil>
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1]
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


# ---------------------------------------------------------------- kuali
def cauldron(cx):
    body = [(0, 0.34), (0.45, 0.36), (0.78, 0.50), (1.02, 0.78), (1.13, 1.12),
            (1.08, 1.45), (0.93, 1.70), (0.84, 1.82), (0.86, 1.92), (0.74, 1.92), (0.72, 1.80), (0, 1.76)]
    lathe(body, (cx, 0, 0), IRON, 0.032)
    torus((cx, 0, 1.91), 0.85, 0.11, GOLD, 0.024)
    torus((cx, 0, 1.74), 0.92, 0.035, IRON_D, 0.012)
    torus((cx, 0, 1.12), 1.135, 0.075, IRON_D)
    for i in range(16):
        a = 2 * math.pi * i / 16 + 0.1
        ball((cx + 1.205 * math.cos(a), 1.205 * math.sin(a), 1.12), (0.05,) * 3, GOLD, 0.012)
    # lambang bulan dan bintang di perut kuali
    moon = [(0.20 * math.cos(math.radians(a)), 0.20 * math.sin(math.radians(a))) for a in range(60, 301, 20)]
    moon += [(0.07 + 0.14 * math.cos(math.radians(a)), 0.155 * math.sin(math.radians(a))) for a in range(270, 89, -20)]
    prism(moon, 0.06, (cx - 0.04, -1.07, 0.78), GOLD, rot=(math.radians(-24), 0, 0), bevel=0.01)
    star((cx + 0.14, -1.11, 0.84), 0.09, GOLD)
    # gagang cincin
    for s in (-1, 1):
        ball((cx + s * 1.04, -0.05, 1.55), (0.14, 0.14, 0.14), IRON_D)
        torus((cx + s * 1.18, -0.12, 1.36), 0.2, 0.048, GOLD, rot=(math.radians(90), math.radians(-s * 18), 0))
    # kaki cakar
    for s, y in ((-1, -0.55), (1, -0.55), (0, 0.8)):
        tube([(cx + s * 0.58, y * 0.8, 0.58), (cx + s * 0.82, y, 0.30), (cx + s * 0.80, y - 0.04, 0.08)],
             0.14, IRON_D, taper=[1.15, 0.85, 1.0])
        ball((cx + s * 0.80, y - 0.07, 0.07), (0.17, 0.17, 0.09), GOLD)
    # cairan, tumpahan, gelembung
    lathe([(0, 1.99), (0.5, 1.965), (0.77, 1.90), (0, 1.88)], (cx, 0, 0), BREW, 0)
    for a, r in ((200, 0.09), (250, 0.06), (320, 0.08)):
        a = math.radians(a)
        x, y = cx + 0.93 * math.cos(a), 0.93 * math.sin(a)
        tube([(x, y, 1.96), (x * 1.0, y - 0.05, 1.82), (x, y - 0.07, 1.66)], r, BREW, 0.014, [0.9, 0.55, 0.75])
        ball((x, y - 0.075, 1.62), (r * 0.95,) * 3, BREW, 0.014)
    for x, y, z, r in ((-0.38, -0.2, 2.05, 0.17), (0.05, 0.1, 2.02, 0.11), (0.34, -0.25, 2.08, 0.14),
                       (-0.1, -0.45, 1.98, 0.08), (0.5, 0.15, 2.0, 0.07)):
        ball((cx + x, y, z), (r, r, r * 0.9), BREW, 0.014)
        ball((cx + x - r * 0.35, y - r * 0.85, z + r * 0.35), (r * 0.22, r * 0.12, r * 0.22), FOAM, 0)
    for x, z, r in ((-0.25, 2.42, 0.09), (0.18, 2.62, 0.065), (-0.02, 2.82, 0.04)):
        ball((cx + x, -0.2, z), (r,) * 3, FOAM, 0.012)
    # kayu bakar (ujung depan terlihat, saling menyilang) dan api
    for p0, p1 in (((-1.05, -1.25, 0.10), (0.15, -0.55, 0.16)), ((1.05, -1.25, 0.10), (-0.15, -0.55, 0.16)),
                   ((-0.22, -1.38, 0.08), (0.05, -0.5, 0.26))):
        a, b = Vector((cx + p0[0], p0[1], p0[2])), Vector((cx + p1[0], p1[1], p1[2]))
        tube([a, b], 0.12, BARK)
        d = (a - b).normalized()
        for radius, mat, lift in ((0.092, WOOD, 0.004), (0.045, CORK, 0.012)):
            on_surface(a + d * lift, d, (radius, radius, 0.012), mat, 0)
    flame = [(0, 0), (0.12, 0.05), (0.15, 0.16), (0.10, 0.30), (0.04, 0.42), (0, 0.52)]
    for x, y, s in ((-0.45, -0.86, 0.95), (-0.12, -0.95, 0.72), (0.2, -0.9, 1.05), (0.52, -0.84, 0.66)):
        o = lathe([(r * s, z * s) for r, z in flame], (cx + x, y, 0.05), FIRE_O, 0.018, 32)
        o.rotation_euler = (0, math.radians(random.uniform(-14, 14)), 0)
        lathe([(r * s * 0.55, z * s * 0.6) for r, z in flame], (cx + x, y - 0.13 * s, 0.05), FIRE_Y, 0, 32)


# ---------------------------------------------------------------- jamur
def cap(cx, cy, base, s, spots=True):
    prof = [(0, 0.66), (0.30, 0.63), (0.58, 0.50), (0.78, 0.30), (0.88, 0.10),
            (0.86, -0.02), (0.76, -0.06), (0.66, 0.0)]
    lathe([(r * s, z * s + base) for r, z in prof], (cx, cy, 0), RED, 0.028 * max(s, 0.6))
    lathe([(0.66 * s, base), (0.4 * s, base + 0.08 * s), (0.2 * s, base + 0.05 * s)], (cx, cy, 0), GILL, 0.012)
    for i in range(30):
        a = 2 * math.pi * i / 30
        tube([(cx + 0.24 * s * math.cos(a), cy + 0.24 * s * math.sin(a), base + 0.03 * s),
              (cx + 0.66 * s * math.cos(a), cy + 0.66 * s * math.sin(a), base - 0.02 * s)], 0.014 * s, GILL, 0)
    if not spots:
        return
    # (sudut, indeks profil, pecahan menuju indeks berikut, ukuran)
    for ang, i, t, r in ((250, 1, 0.5, .17), (300, 2, 0.6, .13), (212, 2, 0.5, .12), (275, 3, 0.55, .085),
                         (335, 1, 0.3, .12), (185, 3, 0.2, .09), (232, 3, 0.8, .06), (20, 2, 0.3, .12),
                         (130, 2, 0.4, .11), (318, 3, 0.7, .07)):
        a = math.radians(ang)
        (r0, z0), (r1, z1) = prof[i], prof[i + 1]
        rr, zz = r0 + (r1 - r0) * t, z0 + (z1 - z0) * t
        nr, nz = -(z1 - z0), (r1 - r0)
        nrm = (nr * math.cos(a), nr * math.sin(a), nz)
        pos = (cx + rr * s * math.cos(a), cy + rr * s * math.sin(a), base + zz * s)
        on_surface(pos, nrm, (r * s, r * s * 0.85, 0.035 * s), CREAM)


def mushroom(cx):
    lathe([(0, 0.0), (0.66, 0.02), (0.78, 0.14), (0.66, 0.28), (0.3, 0.34), (0, 0.35)], (cx, 0, 0), STONE, 0.026)
    for x, y, r in ((-0.72, -0.35, 0.14), (0.75, -0.25, 0.18), (0.55, -0.62, 0.09)):
        ball((cx + x, y, r * 0.6), (r, r * 0.8, r * 0.7), STONE, 0.018)
    stem = [(0, 0.28), (0.34, 0.30), (0.39, 0.46), (0.30, 0.72), (0.245, 1.05), (0.27, 1.36), (0, 1.38)]
    lathe(stem, (cx, 0, 0), CREAM, 0.028)
    lathe([(0.25, 1.17), (0.40, 1.00), (0.43, 0.93), (0.34, 0.96), (0.26, 1.02)], (cx, 0, 0), GILL, 0.018)
    for z0, x in ((0.45, -0.14), (0.52, 0.17), (0.7, 0.02)):
        tube([(cx + x, -0.34, z0), (cx + x * 0.9, -0.31, z0 + 0.14)], 0.012, GILL, 0)
    cap(cx, 0, 1.34, 1.02)
    # anak jamur
    lathe([(0, 0.2), (0.15, 0.22), (0.11, 0.45), (0.10, 0.72), (0, 0.73)], (cx + 0.56, -0.42, 0), CREAM, 0.022)
    cap(cx + 0.56, -0.42, 0.70, 0.38)
    # rumput
    for gx, gy in ((-0.52, -0.55), (0.22, -0.72), (0.8, -0.1), (-0.8, 0.0)):
        for k in range(5):
            lean = (k - 2) * 0.09 + random.uniform(-0.03, 0.03)
            h = random.uniform(0.24, 0.46)
            tube([(cx + gx, gy, 0.08), (cx + gx + lean * 0.5, gy - 0.02, 0.08 + h * 0.65),
                  (cx + gx + lean * 1.5, gy - 0.04, 0.08 + h)], 0.035,
                 GREEN if k % 2 else LEAF_D, 0.012, [1.0, 0.7, 0.05])


# ---------------------------------------------------------------- botol
def potion(cx):
    lathe([(0, 0.0), (0.56, 0.02), (0.60, 0.12), (0.50, 0.17), (0, 0.18)], (cx, 0, 0), GOLD, 0.024)
    # kaca bagian atas dan cairan bagian bawah
    lathe([(0.775, 1.04), (0.72, 1.22), (0.58, 1.44), (0.34, 1.62), (0.25, 1.74), (0.25, 2.0), (0, 2.01)],
          (cx, 0, 0), GLASS, 0.028)
    lathe([(0, 0.14), (0.42, 0.17), (0.66, 0.34), (0.78, 0.62), (0.80, 0.85), (0.775, 1.04), (0, 1.05)],
          (cx, 0, 0), JUICE, 0.028)
    torus((cx, 0, 1.05), 0.765, 0.026, FOAM, 0.008)
    for x, z, r in ((-0.34, 0.46, 0.09), (-0.16, 0.34, 0.05), (0.38, 0.82, 0.07), (0.25, 0.92, 0.035)):
        ball((cx + x, -0.77, z), (r, 0.04, r), FOAM, 0.01)
    # kilap kaca
    tube([(cx - 0.55, -0.60, 0.62), (cx - 0.60, -0.60, 0.95), (cx - 0.45, -0.60, 1.30)], 0.05, CREAM, 0, [0.2, 1.0, 0.3])
    ball((cx - 0.33, -0.56, 1.46), (0.05, 0.03, 0.06), CREAM, 0)
    # kerah emas, gabus, segel
    for z, r in ((1.66, 0.30), (2.0, 0.29)):
        torus((cx, 0, z), r, 0.065, GOLD, 0.018)
    lathe([(0, 2.0), (0.20, 2.01), (0.25, 2.34), (0.21, 2.40), (0, 2.42)], (cx, 0, 0), CORK, 0.024)
    for x, y, z in ((-0.08, -0.22, 2.2), (0.1, -0.21, 2.28), (0.02, -0.23, 2.1)):
        ball((cx + x, y, z), (0.022, 0.01, 0.018), BARK, 0)
    # tali dan label bersimbol daun
    torus((cx, 0, 1.83), 0.262, 0.026, WOOD, 0.01)
    tube([(cx + 0.1, -0.27, 1.82), (cx + 0.34, -0.55, 1.66), (cx + 0.46, -0.72, 1.45)], 0.016, WOOD, 0.008)
    tag = [(-0.2, -0.3), (0.2, -0.3), (0.2, 0.16), (0.0, 0.32), (-0.2, 0.16)]
    tilt = (0, math.radians(-12), 0)
    prism(tag, 0.05, (cx + 0.50, -0.82, 1.14), CREAM, rot=tilt)
    torus((cx + 0.55, -0.855, 1.33), 0.04, 0.012, BARK, 0, rot=(math.radians(90), 0, 0))
    leaf = [(0, -0.17), (0.11, -0.05), (0.09, 0.08), (0, 0.17), (-0.09, 0.08), (-0.11, -0.05)]
    prism(leaf, 0.03, (cx + 0.49, -0.86, 1.08), GREEN, rot=(0, math.radians(18), 0), bevel=0.008)
    tube([(cx + 0.53, -0.89, 0.95), (cx + 0.49, -0.89, 1.08), (cx + 0.46, -0.89, 1.18)], 0.009, LEAF_D, 0)


cauldron(-2.55)
mushroom(0.35)
potion(2.75)
for x, z, r in ((-3.85, 2.45, 0.17), (-1.35, 2.75, 0.12), (1.45, 2.3, 0.1), (3.75, 1.95, 0.19),
                (1.95, 1.9, 0.11), (3.45, 2.55, 0.09)):
    star((x, -0.3, z), r, FIRE_Y)

# ---------------------------------------------------------------- kamera, cahaya, render
cam = bpy.data.cameras.new("cam")
cam.type, cam.ortho_scale = "ORTHO", 8.6
co = bpy.data.objects.new("cam", cam)
sc.collection.objects.link(co)
tilt, target = math.radians(20), Vector((0.05, 0, 1.4))
co.location = target + Vector((0, -12 * math.cos(tilt), 12 * math.sin(tilt)))
co.rotation_euler = (math.radians(70), 0, 0)
sc.camera = co


def sun(rot, energy, color):
    d = bpy.data.lights.new("sun", "SUN")
    d.energy, d.color, d.use_shadow = energy, color, False
    o = bpy.data.objects.new("sun", d)
    o.rotation_euler = [math.radians(a) for a in rot]
    sc.collection.objects.link(o)


sun((45, -40, 0), 3.0, (1.0, 0.95, 0.88))
sun((60, 50, 0), 0.6, (0.75, 0.82, 1.0))

sc.render.engine = "BLENDER_EEVEE_NEXT"
sc.render.film_transparent = True
sc.eevee.taa_render_samples = 64
sc.render.dither_intensity = 0.0
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 2000, 940
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.filepath = os.path.join(OUT, "contoh_toon_v2.png")
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), "uji_gaya.blend"))
print("SELESAI")
