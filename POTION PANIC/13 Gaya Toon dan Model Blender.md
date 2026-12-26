# Gaya Toon dan Model Blender
Kembali: [[00 Beranda]] · Daftar file: [[11 Daftar Aset Lengkap]]

**Gaya: stylized toon detail.** Catatan ini **menggantikan** bagian "Gaya" dan batas poligon di [[07 Aset Blender]].

![[contoh_toon.png]]
Contoh di atas dirender dengan resep di bawah, di Blender 4.5 LTS pada komputer proyek. Ini uji material dan garis luar, **belum** tingkat detail akhir.

## Standar detail (versi 2)
**Patokan yang sudah disetujui (2026-12-26).** Berlaku untuk semua aset; karakter dan latar belum dibuat.
![[contoh_toon_v2.png]]
Sumber: `blender/uji_gaya.py` (file `.blend` hasilnya `blender/uji_gaya.blend`). Versi ini yang jadi patokan, bukan `contoh_toon.png`.

Tiap aset utama minimal punya:
- [ ] Bentuk utama dari profil putar atau model khusus, bukan bola dan silinder polos
- [ ] 3 lapis detail: struktur (sabuk, kerah), hiasan (paku, lambang, label), sentuhan hidup (tetesan, gelembung, rumput)
- [ ] Minimal 4 warna material
- [ ] Garis cahaya tepi (rim) pada logam, kaca, dan permukaan mengilap
- [ ] Alas atau pijakan supaya benda tidak terasa melayang (kecuali ikon di rak)
- [ ] Versi ikon 128 px dicek terpisah; buang detail yang jadi kotoran saat kecil

Kilau bintang pada contoh hanya hiasan presentasi; di game dibuat sebagai VFX.

## Aturan gaya
1. **Tiga nada** per material: bayangan, dasar, sorot. Batasnya tegas, tanpa gradasi.
2. **Garis luar** warna tinta `#24162B` (metode inverted hull). Tebal 0,025 untuk properti; 0,02 untuk detail kecil; 0,03 untuk karakter.
3. **Bayangan lebih ungu**, sorot lebih hangat. Jangan sekadar menggelapkan warna dasar.
4. **Bentuk:** proporsi dilebih-lebihkan, sudut selalu dibevel, tidak ada tepi setajam silet.
5. **Detail** dibangun dari bentuk (paku, sabuk, retakan, jahitan), bukan tekstur foto. Aturan 70/20/10: bentuk besar, sedang, kecil.
6. **Keterbacaan:** siluet harus dikenali pada 64 px. Detail yang hilang di HP tidak usah dibuat.

## Palet (dasar / bayangan / sorot)
| Material | Dasar | Bayangan | Sorot |
|---|---|---|---|
| Besi kuali | #514B7A | #312C50 | #7E78AE |
| Emas | #F2B84B | #B9772C | #FFE08A |
| Kayu | #8A5A3B | #5B3550 | #B77F52 |
| Batu | #8C87A8 | #5F5A80 | #B7B3CE |
| Cairan toska | #5AD1C8 | #2F8F94 | #B5F5E6 |
| Merah | #E4586E | #A82F55 | #FF94A0 |
| Hijau | #8ED16A | #4E9160 | #C6F29A |
| Ungu | #A77BF3 | #6C4BB8 | #D0B5FF |
| Krem | #FFF4DC | #CDB693 | #FFFFFF |
| Kulit | #F2B48C | #C4766E | #FFD6B5 |

## Kamera, cahaya, render
- Kamera ortografik, `rotation_euler = (70°, 0, 0)` (menunduk 20°).
- Matahari key `(45°, -40°, 0)`, energi 3, `#FFF2E0`; fill `(60°, 50°, 0)`, energi 0,6, `#BFD1FF`. **Bayangan lampu dimatikan** (kalau nyala, muncul noda bulat pada material toon).
- EEVEE, sampel 64, View Transform **Standard**, dither 0, latar transparan.
- Render 2× ukuran sprite lalu diperkecil, supaya garis halus.

## Spesifikasi model
Satuan Blender; origin di tengah dasar objek.

### Kuali (tinggi ±2)
| Bagian | Bentuk | Detail |
|---|---|---|
| Badan | bola 1,1×1,1×0,9, bagian atas dipotong | sabuk besi di tengah + 8 paku |
| Bibir | torus R 0,82 / r 0,13, emas | 2 takik aus |
| Gagang | 2 torus kecil di sisi | cincin gantung |
| Kaki | 3 kaki pendek membulat | |
| Cairan | piringan sedikit cekung | 3–6 gelembung |

Status: kosong (tanpa cairan), terisi (bahan menyembul), merebus, matang (kilau), peringatan (miring ±5°, warna merah), gosong (retak, hitam), kotor (noda jelaga), terbakar (api di atas).

### Bahan
| Model | Cara membentuk | Detail |
|---|---|---|
| Jamur | silinder batang + kubah pipih | 5 bintik timbul, insang di bawah, rumput di kaki |
| Mint | 3 daun dari plane disubdivisi | tulang daun timbul, kristal es kecil |
| Bulu Phoenix | plane melengkung + tulang bulu | 3 lapis warna merah→kuning, 2 bara |
| Kristal Bulan | prisma 6 sisi + 2 prisma kecil | alas batu, bintang kecil |
| Tulang | silinder + 4 bola ujung | retakan; versi potong: 3 ruas |
| Slime | bola diratakan bawahnya | 2 mata, mulut, gelembung dalam |
| Bunga Tidur | 6 kelopak kuncup | tangkai melingkar, serbuk |
| Akar Petir | curve zigzag dengan bevel meruncing | 2 cabang, percikan |
| Embun Perak | tetesan di atas daun | 2 tetes kecil |
| Sisik Naga | perisai lengkung | 3 alur, tepi emas |

### Botol
Satu pabrik: badan (bentuk sesuai tabel di [[11 Daftar Aset Lengkap]]) + leher + gabus + label kertas bersimbol. Cairan diisi 75%, dengan garis permukaan dan 2 gelembung.

### Karakter (tinggi ±3, kepala 40% dari tinggi)
- Badan dasar sama: kepala, torso, 2 lengan, tangan berjari 3 + jempol. Kaki tertutup meja, tidak perlu dibuat.
- Wajah: mata besar (putih, iris, kilau), alis terpisah supaya ekspresi mudah, mulut dari curve.
- Rig sederhana: tulang pinggang, dada, kepala, lengan atas/bawah, tangan; alis dan mulut pakai shape key.

| Karakter | Pembeda siluet | Warna utama |
|---|---|---|
| Petani | topi jerami lebar, sehelai jerami | cokelat, hijau |
| Ksatria | helm besar berbulu, perisai | baja, merah |
| Penyihir Tua | topi bengkok, hidung panjang, tongkat | ungu |
| Goblin | telinga sangat panjang, gigi satu | hijau lumut |
| Nenek | sanggul, kacamata bulat, syal | merah muda pucat |
| Naga Kecil | tanduk, sayap, moncong | toska |
| Bajak Laut | topi tricorn, penutup mata, beo | merah tua, emas |
| Robot | kepala kotak, antena, baut | perunggu berkarat |
| Hantu | ekor melayang, tanpa lengan bawah | putih kebiruan |
| Putri Bulan | mahkota sabit, rambut panjang | perak, biru malam |
| Penyihir magang | topi kecil kebesaran, celemek | toska, krem |

### Animasi karakter (12 fps)
| Nama | Frame | Gerak |
|---|---|---|
| idle (loop) | 8 | napas: dada naik 3%, kedip di frame 6 |
| happy | 4 | jongkok kecil, lompat, mata melengkung, mendarat |
| angry | 4 | alis turun, badan condong, tangan naik, guncang |
| cast (penyihir) | 6 | angkat tongkat, putar, hentak |
| sneeze (naga) | 6 | tarik napas 3 frame, bersin 2, goyang 1 |

### Latar (1680×960)
Lapisan terpisah: dinding, jendela, rak hiasan, properti tema, meja depan. Latar dibuat **lebih redup dan garisnya lebih tipis (0,015)** daripada benda yang bisa diketuk.

## Daftar periksa tiap aset
- [ ] Skala dan rotasi sudah diterapkan
- [ ] Tiga nada terlihat, garis luar utuh
- [ ] Terbaca pada 64 px dan dalam hitam-putih
- [ ] Posisi tidak melompat antar frame
- [ ] Nama file sesuai daftar

## Skrip yang sudah diuji
Skrip ini yang menghasilkan gambar contoh. Jadikan dasar `studio.py`.
```
blender --background --factory-startup --python toon_test.py -- C:\path\hasil.png
```
```python
import bpy, math, sys
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def lin(h):
    def f(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16)) for i in (0, 2, 4)) + (1.0,)

def toon(name, base, shade, light):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; n.clear()
    diff = n.new("ShaderNodeBsdfDiffuse")
    s2r = n.new("ShaderNodeShaderToRGB")
    ramp = n.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = lin(shade)
    e[1].position = 0.25; e[1].color = lin(base)
    e.new(0.75).color = lin(light)
    em = n.new("ShaderNodeEmission"); out = n.new("ShaderNodeOutputMaterial")
    l.new(diff.outputs[0], s2r.inputs[0]); l.new(s2r.outputs[0], ramp.inputs[0])
    l.new(ramp.outputs[0], em.inputs[0]); l.new(em.outputs[0], out.inputs[0])
    return m

ink = bpy.data.materials.new("ink"); ink.use_nodes = True
ink.use_backface_culling = True
n = ink.node_tree.nodes; n.clear()
em = n.new("ShaderNodeEmission"); em.inputs[0].default_value = lin("24162B")
ink.node_tree.links.new(em.outputs[0], n.new("ShaderNodeOutputMaterial").inputs[0])

def finish(o, mat, outline=0.025):
    o.data.materials.clear(); o.data.materials.append(mat); o.data.materials.append(ink)
    for p in o.data.polygons: p.use_smooth = True
    s = o.modifiers.new("outline", "SOLIDIFY")
    s.thickness = outline; s.offset = 1; s.use_flip_normals = True; s.material_offset = 1
    return o

def ball(loc, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=loc)
    o = bpy.context.object; o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, mat)

def ring(loc, major, minor, mat):
    bpy.ops.mesh.primitive_torus_add(location=loc, major_radius=major, minor_radius=minor,
                                     major_segments=64, minor_segments=16)
    return finish(bpy.context.object, mat)

def cyl(loc, r, d, mat, bevel=0.06):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=d, location=loc)
    o = bpy.context.object
    b = o.modifiers.new("bevel", "BEVEL"); b.width = bevel; b.segments = 3
    return finish(o, mat)

iron = toon("iron", "514B7A", "312C50", "7E78AE")
gold = toon("gold", "F2B84B", "B9772C", "FFE08A")
brew = toon("brew", "5AD1C8", "2F8F94", "B5F5E6")
red = toon("red", "E4586E", "A82F55", "FF94A0")
cream = toon("cream", "FFF4DC", "CDB693", "FFFFFF")

# kuali
ball((-1.6, 0, 1.0), (1.1, 1.1, 0.9), iron)
ring((-1.6, 0, 1.72), 0.82, 0.13, gold)
cyl((-1.6, 0, 1.70), 0.74, 0.08, brew, 0.02)
for dx, dz, r in ((-0.3, 1.95, 0.17), (0.2, 2.1, 0.12), (0.35, 1.88, 0.09)):
    ball((-1.6 + dx, -0.2, dz), (r, r, r), brew)
for x in (-0.65, 0.65):
    ball((-1.6 + x, -0.2, 0.17), (0.22, 0.22, 0.2), iron)
# jamur
cyl((0.75, 0, 0.45), 0.3, 0.9, cream, 0.14)
ball((0.75, 0, 1.1), (0.75, 0.75, 0.48), red)
for x, y, z in ((0.45, -0.57, 1.3), (0.98, -0.62, 1.2), (0.75, -0.3, 1.52)):
    ball((x, y, z), (0.13, 0.07, 0.11), cream)
# botol
ball((2.45, 0, 0.72), (0.66, 0.66, 0.66), brew)
cyl((2.45, 0, 1.55), 0.22, 0.45, cream)
cyl((2.45, 0, 1.9), 0.27, 0.25, gold)

cam = bpy.data.cameras.new("cam"); cam.type = "ORTHO"; cam.ortho_scale = 6.4
co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co)
tilt = math.radians(20); target = Vector((0.2, 0, 1.05))
co.location = target + Vector((0, -10 * math.cos(tilt), 10 * math.sin(tilt)))
co.rotation_euler = (math.radians(70), 0, 0); sc.camera = co

def sun(name, rot, energy, color):
    d = bpy.data.lights.new(name, "SUN"); d.energy = energy; d.color = color; d.use_shadow = False
    o = bpy.data.objects.new(name, d); o.rotation_euler = [math.radians(a) for a in rot]
    sc.collection.objects.link(o)

sun("key", (45, -40, 0), 3.0, (1.0, 0.95, 0.88))
sun("fill", (60, 50, 0), 0.6, (0.75, 0.82, 1.0))

sc.render.engine = "BLENDER_EEVEE_NEXT"
sc.render.film_transparent = True
sc.eevee.taa_render_samples = 64
sc.render.dither_intensity = 0.0
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 1280, 640
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("SELESAI", OUT)
```
