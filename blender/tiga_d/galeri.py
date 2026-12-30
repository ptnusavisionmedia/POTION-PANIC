"""Studio potret untuk berkas .blend. Lampu dan material tidak masuk ke GLB."""
from pahat import *
import os


def pigment(m):
    m.use_nodes = True
    tree = m.node_tree
    nodes = tree.nodes
    bs = nodes.get("Principled BSDF")
    def node(name, x, z):
        n = nodes.new("ShaderNode"+name)
        n.location=(x,z)
        return n
    def wire(socket, target):
        tree.links.new(socket,target)
    col = node("VertexColor",-1100,260)
    col.layer_name="Col"
    gamma = node("Gamma",-650,360)
    gamma.inputs[1].default_value=2.12
    wire(col.outputs[0],gamma.inputs[0])
    wire(gamma.outputs[0],bs.inputs["Base Color"])
    uv=node("UVMap",-1100,-100)
    uv.uv_map="UVMap"
    split=node("SeparateXYZ",-830,-120)
    wire(uv.outputs[0],split.inputs[0])
    metal= node("Math",-350,-90)
    metal.operation="COMPARE"
    wire(split.outputs[0],metal.inputs[0])
    metal.inputs[1].default_value=METAL
    metal.inputs[2].default_value=.1
    wire(metal.outputs[0],bs.inputs["Metallic"])
    gloss = node("Math",-350,120)
    gloss.operation="MULTIPLY_ADD"
    wire(col.outputs[1],gloss.inputs[0])
    gloss.inputs[1].default_value=-.53
    gloss.inputs[2].default_value=.735
    wire(gloss.outputs[0],bs.inputs["Roughness"])
    wire(gamma.outputs[0],bs.inputs["Emission Color"])
    # UV dalam Blender menyimpan 1 - emisi karena orientasi v pada glTF.
    inv = node("Math",-350,-300)
    inv.operation="MULTIPLY_ADD"
    wire(split.outputs[1],inv.inputs[0])
    inv.inputs[1].default_value=-1.5
    inv.inputs[2].default_value=1.5
    wire(inv.outputs[0],bs.inputs["Emission Strength"])
    bs.inputs["Specular IOR Level"].default_value=.26


def place(o,pos,target):
    o.location=Vector(pos)
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()


def lights(width,center):
    scene=bpy.context.scene
    scene.world=bpy.data.worlds.new("Langit")
    scene.world.color=(.055,.076,.117)
    scene.render.engine="CYCLES"
    scene.cycles.samples=8
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=3
    scene.render.resolution_percentage=100
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scale = max(1,width/5)
    for name,loc,power,size,color in [
            ("Utama",(-3.8,-4.6,4.1),760,4.0,(1,.81,.64)),
            ("Pantul",(4.1,-4.7,1.7),435,4.5,(.59,.74,1)),
            ("Pinggir",(2.2,2.45,3.5),1260,3.7,(.59,.87,1)),
            ("Mata",(0,-4,-1.2),100,3,(1,.77,.62))]:
        bpy.ops.object.light_add(type="AREA")
        o=bpy.context.object
        o.name=name
        place(o,Vector(center)+Vector(loc)*scale,center)
        o.data.energy=power*scale**2
        o.data.size=size*scale
        o.data.color=color
    bpy.ops.object.camera_add()
    cam=scene.camera=bpy.context.object
    cam.name="Jajaran"
    cam.data.type="ORTHO"
    cam.data.ortho_scale=width
    place(cam,Vector(center)+Vector((0,-28,0)),center)
    return cam


def studio(models,out,render):
    scene=bpy.context.scene
    pigment(bpy.data.materials["Pigmen"])
    cols=min(len(models),5)
    rows=math.ceil(len(models)/cols)
    width=cols*2.84+.36
    height=rows*4.22+.34
    for i,(who,body) in enumerate(models.items()):
        body.location.x = (i%cols-(cols-1)*.5)*2.84
        body.location.z = ((rows-1)*.5-i//cols)*4.22
        body.rotation_euler.z = (.15,-.16,.18,-.21,.07)[i%5]
    lights(max(width,height),(0,0,1.98))
    # Pilih kamera potret dari Outliner untuk memeriksa wajah tanpa memindahkan model.
    portraits=bpy.data.collections.new("Kamera Potret")
    scene.collection.children.link(portraits)
    for who,body in models.items():
        data=bpy.data.cameras.new("Potret "+who)
        data.type="ORTHO"
        data.ortho_scale=2.51*max(1,width/height)
        cam=bpy.data.objects.new(data.name,data)
        portraits.objects.link(cam)
        target=body.location+Vector((0,0,2.72))
        place(cam,target+Vector((0,-12,.13)),target)
    scene.render.resolution_x=int(width*160)
    scene.render.resolution_y=int(height*160)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active=None
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                space=area.spaces.active
                space.overlay.show_overlays=False
                space.shading.type="SOLID"
                space.shading.color_type="VERTEX"
                space.shading.show_cavity=True
                space.shading.cavity_type="WORLD"
                space.region_3d.view_perspective='CAMERA'
                space.region_3d.view_camera_zoom=8
                space.region_3d.view_distance=8
                space.region_3d.view_location=Vector((0,0,1.98))
    scene.render.filepath="//Galeri.png"
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,"Pelanggan.blend"),compress=True)
    if render:
        bpy.ops.render.render(write_still=True)
