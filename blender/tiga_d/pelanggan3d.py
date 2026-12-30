"""Buat model Potion Panic dari nol dalam Blender 4.5.
blender -b --factory-startup -P pelanggan3d.py -- <folder> [nama ...] [--studio]
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pahat import *

CAST = ("farmer", "knight", "witch", "goblin", "granny", "dragon", "pirate", "robot", "ghost", "princess")
PARENT = {"head": "body", "armL": "body", "armR": "body", "elbowL": "armL", "elbowR": "armR"}
PARENT.update({n: "head" for n in ("lidL", "lidR", "browL", "browR", "mouth_idle", "mouth_happy", "mouth_angry")})


# Kepadatan segitiga: per panjang dan per luas bagian. Di HP pelanggan hanya setinggi
# sekitar 400 piksel, jadi bagian kecil tidak perlu ratusan segitiga.
PER_LENGTH, PER_AREA, SKIN_LIMIT = 170, 220, 7000


def lighten(part):
    """Sederhanakan satu bagian sesuai ukurannya. Lekuk tajam dan warna titik tetap terjaga."""
    mesh = part.data
    count = sum(len(p.vertices) - 2 for p in mesh.polygons)
    size = [max(v.co[i] for v in mesh.vertices) - min(v.co[i] for v in mesh.vertices) for i in range(3)]
    area = sum(p.area for p in mesh.polygons)
    goal = 24 + PER_LENGTH * Vector(size).length + PER_AREA * area
    if round(mesh.uv_layers[0].data[0].uv[0]) == SKIN:
        goal = min(SKIN_LIMIT, goal * 5)
    if count <= goal * 1.1:
        return
    mod = part.modifiers.new("Ringan", "DECIMATE")
    mod.ratio = goal / count
    bpy.context.view_layer.objects.active = part
    bpy.ops.object.modifier_apply(modifier=mod.name)


def assemble(who, out):
    groups.clear()
    groups_origin.clear()
    groups_origin.update(body=Vector(), head=Vector((0, 0, NECK)))
    random.seed(who)
    if who == "dragon":
        from naga import dragon
        dragon()
    elif who == "robot":
        from automaton import robot
        robot()
    else:
        from wajah import portrait
        from atelier import style
        face = portrait(who)
        style(face)
        if who != 'ghost':
            from busana import dress
            dress(who, face.skin)
    assert set(groups) == set(PARENT) | {"body"}, (who, list(groups))
    material = bpy.data.materials.get("Pigmen") or bpy.data.materials.new("Pigmen")
    objects = {}
    for key, parts in groups.items():
        if not key.startswith("lid"):  # kelopak punya bentuk kedip, biarkan utuh
            for part in parts:
                lighten(part)
        bpy.ops.object.select_all(action="DESELECT")
        for part in parts:
            part.data.materials.clear()
            part.data.materials.append(material)
            part.select_set(True)
        bpy.context.view_layer.objects.active = parts[0]
        if len(parts) > 1:
            bpy.ops.object.join()
        obj = parts[0]
        obj.name = key
        obj.data.name = key
        objects[key] = obj
        if key.startswith("lid") and who not in ("dragon", "robot"):
            face.blink(obj)
        pivot = groups_origin.get(key, groups_origin["head"])
        obj.data.transform(Matrix.Translation(-pivot), shape_keys=True)
    bpy.ops.object.select_all(action="DESELECT")
    for key, obj in objects.items():
        pivot = groups_origin.get(key, groups_origin["head"])
        if key in PARENT:
            obj.parent = objects[PARENT[key]]
            obj.location = pivot - groups_origin[PARENT[key]]
        else:
            obj.location = pivot
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects["body"]
    result = bpy.ops.export_scene.gltf(filepath=os.path.join(out, who + ".glb"), export_format="GLB",
        use_selection=True, export_yup=True, export_apply=False, export_animations=False,
        export_morph=True, export_vertex_color="ACTIVE", export_materials="EXPORT")
    assert 'FINISHED' in result
    print(f"JADI {who}: {sum(len(o.data.vertices) for o in objects.values())} titik, "
          f"{sum(len(p.vertices) - 2 for o in objects.values() for p in o.data.polygons)} segitiga", flush=True)
    collection = bpy.data.collections.new(who)
    bpy.context.scene.collection.children.link(collection)
    for key, obj in objects.items():
        collection.objects.link(obj)
        bpy.context.scene.collection.objects.unlink(obj)
        obj.name = obj.data.name = who + "." + key
        if key.startswith("lid") and who in ("dragon", "robot"):
            obj.rotation_euler.x = -0.66
        if key.startswith("mouth_") and key != "mouth_idle":
            obj.hide_render = obj.hide_viewport = True
    return objects["body"]


def main(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    out = os.path.abspath(args[0])
    os.makedirs(out, exist_ok=True)
    names = [n for n in args[1:] if not n.startswith("--")] or CAST
    models = {}
    for name in names:
        assert name in CAST, name
        models[name] = assemble(name, out)
    if "--studio" in args:
        from galeri import studio
        studio(models, out, "--render" in args)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:])
