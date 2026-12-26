"""Pembantu bersama untuk benda.py, latar.py, efek.py: bingkai kamera, render 2x lalu diperkecil."""
import bpy, bmesh, math, os, random, sys, tempfile
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from studio import *  # material dan bentuk, sama dengan uji gaya

SPRITES = os.path.join(os.path.dirname(HERE), "potion-panic-", "assets", "sprites")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
# -- <folder_hasil|-> [filter awalan nama ...]
OUT = ARGS[0] if ARGS and ARGS[0] != "-" else SPRITES
ONLY = ARGS[1:]
os.makedirs(OUT, exist_ok=True)

setup_render()
sc.eevee.taa_render_samples = 16  # ditambah supersampling 2x
_cam = bpy.data.cameras.new("cam")
_cam.type = "ORTHO"
CAM = bpy.data.objects.new("cam", _cam)
sc.collection.objects.link(CAM)
sc.camera = CAM
_TMP = os.path.join(tempfile.gettempdir(), "pp_render_%d.png" % os.getpid())


def wanted(name):
    return not ONLY or any(name.startswith(p) for p in ONLY)


def clear():
    for o in list(sc.collection.objects):
        if o.type in {"MESH", "CURVE"}:
            bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.curves):
        for d in list(coll):
            if not d.users:
                coll.remove(d)


def meshes():
    return [o for o in sc.collection.objects if o.type == "MESH"]


def bounds(tilt=20):
    """Kotak pembatas (u0, u1, v0, v1) pada bidang kamera."""
    t = math.radians(tilt)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    lo, hi = np.array([1e9, 1e9]), np.array([-1e9, -1e9])
    for o in meshes():
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        n = len(me.vertices)
        if n:
            co = np.empty(n * 3, np.float32)
            me.vertices.foreach_get("co", co)
            m = np.array(ev.matrix_world)
            w = co.reshape(n, 3) @ m[:3, :3].T + m[:3, 3]
            uv = np.stack([w[:, 0], w[:, 2] * math.cos(t) + w[:, 1] * math.sin(t)], 1)
            lo, hi = np.minimum(lo, uv.min(0)), np.maximum(hi, uv.max(0))
        ev.to_mesh_clear()
    return (lo[0], hi[0], lo[1], hi[1])


def union(a, b):
    return b if a is None else (min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3]))


def aim(frame, w, h, tilt=20, margin=0.05):
    u0, u1, v0, v1 = frame
    bw, bh = (u1 - u0) / (1 - 2 * margin), (v1 - v0) / (1 - 2 * margin)
    view_w = max(bw, bh * w / h)
    _cam.ortho_scale = view_w if w >= h else view_w * h / w
    _cam.clip_end = 200
    t = math.radians(tilt)
    uc, vc = (u0 + u1) / 2, (v0 + v1) / 2
    point = Vector((uc, vc * math.sin(t), vc * math.cos(t)))
    CAM.location = point - Vector((0, math.cos(t), -math.sin(t))) * 40
    CAM.rotation_euler = (math.radians(90 - tilt), 0, 0)


def read_png(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)  # baris 0 = bawah


def write_png(path, a):
    h, w = a.shape[:2]
    img = bpy.data.images.new("out", w, h, alpha=True)
    img.pixels.foreach_set(np.ascontiguousarray(a, np.float32).ravel())
    img.filepath_raw, img.file_format = path, "PNG"
    img.save()
    bpy.data.images.remove(img)


def shrink(a, k):
    """Perkecil k kali dengan rata-rata kotak, alpha diprakalikan."""
    h, w = a.shape[0] // k, a.shape[1] // k
    p = a.copy()
    p[..., :3] *= p[..., 3:]
    p = p.reshape(h, k, w, k, 4).mean((1, 3))
    p[..., :3] /= np.maximum(p[..., 3:], 1e-6)
    return np.clip(p, 0, 1)


def render_array(w, h, ss=2):
    sc.render.resolution_x, sc.render.resolution_y = w * ss, h * ss
    sc.render.filepath = _TMP
    bpy.ops.render.render(write_still=True)
    a = read_png(_TMP)
    return shrink(a, ss) if ss > 1 else a


def shoot(name, w, h, frame=None, tilt=20, margin=0.05, ss=2, post=None):
    aim(frame or bounds(tilt), w, h, tilt, margin)
    a = render_array(w, h, ss)
    edge = max(a[0, :, 3].max(), a[-1, :, 3].max(), a[:, 0, 3].max(), a[:, -1, 3].max())
    if post:
        a = post(a)
    write_png(os.path.join(OUT, name + ".png"), a)
    print("OK", name, "TEPI" if edge > 0.05 else "")


def series(items, w, h, tilt=20, margin=0.05):
    """Beberapa sprite dengan bingkai yang sama: items = [(nama, fungsi_bangun)]."""
    frame = None
    for _, build in items:
        clear()
        random.seed(7)
        build()
        frame = union(frame, bounds(tilt))
    for name, build in items:
        if wanted(name):
            clear()
            random.seed(7)
            build()
            shoot(name, w, h, frame, tilt, margin)


def apply_all(o):
    """Terapkan modifier dan transformasi menjadi mesh biasa."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.transform(o.matrix_world)
    o.modifiers.clear()
    o.data, o.matrix_world = me, Matrix.Identity(4)
    return o


def merged(objs, mat, outline=0.03, voxel=0.028, smooth_it=4):
    """Lebur beberapa bentuk menjadi satu mesh (satu garis luar utuh)."""
    bm = bmesh.new()
    for o in objs:
        apply_all(o)
        bm.from_mesh(o.data)
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    o = obj_from_bm(bm, "merged")
    r = o.modifiers.new("remesh", "REMESH")
    r.mode, r.voxel_size = "VOXEL", voxel
    s = o.modifiers.new("smooth", "SMOOTH")
    s.factor, s.iterations = 0.6, smooth_it
    apply_all(o)
    return finish(o, mat, outline)
