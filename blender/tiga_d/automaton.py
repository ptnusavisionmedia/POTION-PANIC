"""Robot Tua, penyelam pencari bahan ramuan. Satuan dan poros mengikuti aktor.gd."""
from pahat import *


# Kuningan teroksidasi, email hijau laut, besi dan karet.
BRASS = rgb("B66E26")
EDGE = rgb("EFC780")
COPPER = rgb("994B2D")
ENAMEL = rgb("0B494B")
IRON = rgb("40505A")
RUBBER = rgb("131D26")
GLASS_BLUE = rgb("43DDEF")
FACE = Vector((0, 0, 2.75))
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def _aged(p):
    # Patina hijau di sela noda oksidasi yang lebih gelap.
    n = noise.noise(p * 8.3) + 0.44 * noise.noise(p * 33.0)
    stain = mix(BRASS, rgb("622F09"), -n * 1.65)
    return mix(stain * (1.0 + 0.28 * n), rgb("177261"), (-n - 0.24) * 3.6)


def _metal(part, mesh, col):
    return put(part, paint(mesh, col, METAL, 0.74 if col != RUBBER else 0.22))


def _plate(part, c, size, cut, col, bevel=0.014, rot=None):
    """Pelat oktagonal, dua ujung atas dan bawah dipangkas."""
    w, depth, h = (a * 0.5 for a in size)
    profile = [(-w, h-cut), (-w+cut, h), (w-cut, h), (w, h-cut),
               (w, -h+cut), (w-cut, -h), (-w+cut, -h), (-w, -h+cut)]
    obj = prism(c, profile, 2 * depth, rot, 0)
    # Satu bidang miring cukup untuk kisi, baut dan pelat kecil di layar HP.
    modify(obj, "BEVEL", width=bevel, segments=3 if bevel > 0.020 else 1, limit_method="ANGLE")
    if col is _aged:
        # Tambah titik cat hanya di muka pelat datar agar patina tak meregang.
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        f = max((f for f in bm.faces if f.normal.y < -0.99), key=lambda f: f.calc_area())
        bmesh.ops.subdivide_edges(bm, edges=list(f.edges), cuts=5)
        f = max((f for f in bm.faces if f.normal.y < -0.99), key=lambda f: f.calc_area())
        center = f.calc_center_median()
        rim = list(f.verts)
        bm.faces.remove(f)
        prev = rim
        rows = max(3, round(min(w, h) * 29))
        for k in range(1, rows):
            row = [bm.verts.new(v.co.lerp(center, k / rows)) for v in rim]
            for j in range(len(row)):
                bm.faces.new((prev[j-1], prev[j], row[j], row[j-1])).smooth = True
            prev = row
        bm.faces.new(prev).smooth = True
        bm.to_mesh(obj.data)
        bm.free()
    _metal(part, obj, col)


def _turned(part, c, axis, profile, col, seg=24):
    """Bubut dari penampang (posisi sepanjang poros, radius), termasuk tutup."""
    axis = axis.normalized()
    side = axis.orthogonal().normalized()
    up = axis.cross(side)

    def point(u, v):
        z, r = profile[round(u * (len(profile) - 1))]
        a = v * math.tau
        return c + axis * z + (side * math.cos(a) + up * math.sin(a)) * r
    _metal(part, grid(len(profile), seg, point, wrap=True), col)


def _shaft(part, a, b, r, col, seg=16):
    d = (b - a).length
    k = min(d * 0.23, r * 0.13)
    _turned(part, a, b - a, [(0, 0), (0, r-k), (k, r), (d-k, r), (d, r-k), (d, 0)], col, seg)


def _bolt(part, p, axis=-Y, r=0.027):
    _shaft(part, p - axis * 0.007, p + axis * 0.010, r, EDGE, 6)
    _shaft(part, p + axis * 0.009, p + axis * 0.012, r * 0.45, RUBBER, 6)


def _optic(s, tag):
    # Kamera kanan berlensa tele, kiri berlensa lebar. Diafragma di balik kaca.
    c = FACE + Vector((s * 0.225, -0.364, 0.026))
    r = 0.193 if s < 0 else 0.169
    _turned("head", c, -Y, [(0, 0), (0, r+0.015), (0.072, r+0.015), (0.098, r+0.006),
                            (0.133, r), (0.148, r-0.014), (0.148, r-0.036),
                            (0.126, r-0.046), (0.058, r-0.046), (0.058, 0)], _aged, 40)
    _metal("head", torus(c - Y * 0.105, r+0.004, 0.011, RX(math.pi/2), seg=36), COPPER)
    _metal("head", torus(c - Y * 0.148, r-0.034, 0.008, RX(math.pi/2), seg=36), RUBBER)
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        _bolt("head", c - Y * 0.148 + Vector((math.cos(a), 0, math.sin(a))) * (r-0.020), r=0.009)

    def glass(u, v):
        a = v * math.tau
        t = u * 1.17
        return c + Vector((math.cos(a) * math.sin(t), -math.cos(t),
                           math.sin(a) * math.sin(t))) * (r - 0.010)

    def aperture(p):
        d = p - c
        t = math.hypot(d.x, d.z) / r
        if t < 0.27:
            return rgb("010512")
        a = math.atan2(d.z, d.x)
        k = 0.84 + 0.29 * math.sin(12 * a + 4.0 * t) - 0.21 * d.z/r
        return mix(rgb("031521"), GLASS_BLUE * k, g(t, 0.38, 0.103) + g(t, 0.58, 0.027))

    put("head", paint(grid(17, 36, glass, wrap=True), aperture, GLASS, 0.72, 0.32, 0))
    for a, k in ((0.35, 0.098), (0.56, 0.040)):
        axis = Vector((-a, -1, 0.31)).normalized()
        pos = c + axis * (r - 0.009)
        rot = (-Y).rotation_difference(axis).to_matrix()
        put("head", paint(ell(pos, (r*k, 0.002, r*k), 2, rot), rgb("E2FFFF"), GLASS, 0.5, 0.95))

    # Tudung logam berputar tepat di pusat lensa. Celah radial 6 mm.
    lid = "lid" + tag
    groups_origin[lid] = c
    _turned(lid, c, Z, [(math.sin(t) * (r-0.004), math.cos(t) * (r-0.004))
                        for t in (0, 0.12, 0.26, 0.40, 0.56, 0.75, 0.94, 1.14, 1.36, math.pi/2)], ENAMEL, 32)
    _metal(lid, torus(c, r-0.004, 0.005, seg=28), EDGE)

    brow = "brow" + tag
    p = c - Y * 0.132 + Z * (r + 0.044)
    groups_origin[brow] = p
    _shaft("head", p + Y * 0.135, p, 0.028, IRON)
    _plate(brow, p, (0.316, 0.056, 0.059), 0.020, ENAMEL, 0.009, RY(s * 0.09))
    _bolt(brow, p - Y * 0.028, r=0.019)


def _voice():
    p = FACE + Vector((0, -0.403, -0.287))
    _plate("head", p, (0.662, 0.088, 0.206), 0.060, COPPER)
    _plate("head", p - Y * 0.041, (0.576, 0.040, 0.168), 0.047, RUBBER, 0.008)
    for mood, height, color in (("idle", 0.025, GLASS_BLUE), ("happy", 0.095, rgb("76FFE1")),
                                ("angry", -0.082, rgb("FF5B2A"))):
        for i in range(-5, 6):
            t = i / 5.0
            z = height * (t * t - 0.48)
            half = 0.019 + (0.010 if mood != "idle" and abs(i) < 4 else 0.0)
            center = p + Vector((t * 0.231, -0.064, z))
            outline = [(-0.019, -half), (-0.019, half), (0.019, half), (0.019, -half)]
            put("mouth_" + mood, paint(prism(center, outline, 0.012, bevel=0), color, GLASS, 0.24, 0.83))


def _helmet():
    # Rumah optik bersekat, gasket keliling dan pelindung benturan.
    _plate("head", FACE + Y * 0.059, (1.105, 0.812, 0.903), 0.165, _aged, 0.090)
    _plate("head", FACE - Y * 0.213, (1.124, 0.064, 0.910), 0.166, ENAMEL, 0.016)
    _plate("head", FACE - Y * 0.304, (1.106, 0.124, 0.895), 0.158, _aged, 0.034)
    _plate("head", FACE + Vector((0, -0.368, 0.067)), (1.007, 0.054, 0.606), 0.118, COPPER)
    _plate("head", FACE + Vector((0, -0.393, 0.067)), (0.961, 0.048, 0.558), 0.098, RUBBER)
    _plate("head", FACE + Vector((0, -0.062, -0.345)), (0.834, 0.632, 0.312), 0.098, _aged, 0.037)
    _plate("head", FACE + Vector((0, -0.230, -0.466)), (0.506, 0.334, 0.120), 0.042, ENAMEL)
    for i in range(-2, 3):
        _plate("head", FACE + Vector((i * 0.068, -0.394, -0.471)), (0.038, 0.016, 0.059), 0.008, RUBBER, 0.003)
    for s, tag in ((-1.0, "L"), (1.0, "R")):
        _optic(s, tag)
        for x, y, z in ((0.414, -0.418, 0.226), (0.430, -0.418, -0.114), (0.353, -0.378, -0.307)):
            _bolt("head", FACE + Vector((s*x, y, z)), r=0.021)
        # Kuping berisi kumparan penerima dan tiga kisi pembuang panas.
        c = FACE + Vector((s * 0.526, 0.025, 0.013))
        _shaft("head", c, c + X * s * 0.102, 0.244, RUBBER, 28)
        _shaft("head", c + X*s*0.068, c + X*s*0.155, 0.219, _aged, 28)
        _shaft("head", c + X*s*0.154, c + X*s*0.176, 0.162, ENAMEL, 28)
        for k in (-1, 0, 1):
            _plate("head", c + X*s*0.177 + Z*k*0.053, (0.186, 0.018, 0.027), 0.010, RUBBER, 0.004, RZ(math.pi/2))
        hose = [c + X*s*0.042 - Z*0.153, c + Vector((s*0.055, 0.09, -0.313)),
                c + Vector((s*0.010, 0.29, -0.415)), c + Vector((-s*0.24, 0.33, -0.34))]
        _metal("head", tube(hose, 0.037, 10, n=5), COPPER)
    _voice()

    # Antena asimetris dengan isolator dan lampu peringatan merah.
    base = FACE + Vector((-0.304, 0.06, 0.407))
    axis = Vector((-0.31, 0.045, 1.0)).normalized()
    _shaft("head", base, base + axis * 0.124, 0.089, ENAMEL)
    _shaft("head", base + axis * 0.12, base + axis * 0.582, 0.021, EDGE)
    for i in range(3):
        p = base + axis * (0.132 + i * 0.044)
        _shaft("head", p, p + axis * 0.023, 0.057, COPPER)
    _shaft("head", base + axis * 0.512, base + axis * 0.582, 0.046, IRON)
    put("head", paint(ell(base + axis * 0.600, 0.072, 3), rgb("FF593A"), GLASS, 0.92, 0.4))
    for k in range(-1, 3):
        _plate("head", FACE + Vector((k*0.109, 0.053, 0.450)), (0.049, 0.436, 0.024), 0.010, RUBBER, 0.006)


def _boiler():
    # Poros leher, sambungan fleksibel dan katup bahu.
    _shaft("body", Z*1.923, Z*2.322, 0.182, IRON, 28)
    for z in (2.069, 2.139, 2.209):
        _shaft("body", Z*z, Z*(z+0.039), 0.216, COPPER, 28)
    _turned("body", Vector(), Z, [(0.02, 0), (0.02, 0.434), (0.058, 0.496), (0.270, 0.465),
                                   (0.332, 0.38), (0.437, 0.32), (0.95, 0.31)], ENAMEL, 40)
    for i in range(5):
        a = Z * (0.371 + i * 0.104)
        _shaft("body", a, a + Z*0.072, 0.376, IRON, 28)
    for z in (0.092, 0.286, 0.865):
        _shaft("body", Z*z, Z*(z+0.052), 0.503 if z < 0.2 else 0.462, _aged, 32)
    _plate("body", Z*1.465, (1.081, 0.801, 1.179), 0.194, _aged, 0.082)
    _plate("body", Z*1.507 - Y*0.230, (1.129, 0.153, 1.10), 0.172, ENAMEL, 0.042)
    _plate("body", Z*1.512 - Y*0.365, (1.021, 0.136, 1.018), 0.164, _aged, 0.039)
    # Panel tekanan, jarum dan skala dengan batas zona merah.
    c = Vector((-0.159, -0.433, 1.622))
    _shaft("body", c, c-Y*0.066, 0.240, ENAMEL, 40)
    _shaft("body", c-Y*0.062, c-Y*0.075, 0.204, rgb("F2DBA7"), 40)
    _metal("body", torus(c-Y*0.075, 0.208, 0.018, RX(math.pi/2), seg=36), EDGE)
    for i in range(13):
        a = math.radians(-116 + i * 20)
        d = Vector((math.sin(a), 0, math.cos(a)))
        p = c - Y * 0.079
        _shaft("body", p+d*0.181, p+d*(0.129 if i % 3 == 0 else 0.150), 0.009, COPPER if i > 9 else IRON, 6)
    _metal("body", prism(c-Y*0.091, [(-0.044, -0.012), (0.103, 0.124), (0.005, -0.042)], 0.013, bevel=0), rgb("AE2921"))
    _shaft("body", c-Y*0.090, c-Y*0.106, 0.035, IRON)
    for k in range(5):
        v = Vector((0.242, -0.436, 1.486 + k*0.072))
        _plate("body", v, (0.264, 0.039, 0.049), 0.015, RUBBER, 0.006)
        _plate("body", v+Z*0.016-Y*0.020, (0.271, 0.040, 0.022), 0.009, ENAMEL, 0.004, RX(-0.22))
    _plate("body", Vector((0, -0.428, 1.190)), (0.684, 0.047, 0.162), 0.054, COPPER)
    for i in range(-3, 4):
        p = Vector((0.079*i, -0.455, 1.189))
        _shaft("body", p+Y*0.008, p-Y*0.015, 0.036, RUBBER)
        put("body", paint(ell(p - Y*0.018, (0.026, 0.010, 0.026), 2), GLASS_BLUE if i < 1 else IRON, GLASS, 0.75, 0.34))
    for s in (-1, 1):
        for x, z in ((0.292, 1.908), (0.436, 1.374), (0.353, 1.138)):
            _bolt("body", Vector((x*s, -0.433, z)))
        _metal("body", tube([(0.334*s, -0.16, 1.948), (0.370*s, -0.148, 2.103),
                             (0.311*s, 0.021, 2.204), (0.130*s, 0.102, 2.172)], 0.046, 10), COPPER)
        _metal("body", tube([(s*0.309, -0.261, 0.939), (s*0.384, -0.255, 0.704),
                             (s*0.373, -0.191, 0.430), (s*0.345, -0.136, 0.246)], 0.044, 10), COPPER)


def _arm(s, tag):
    arm, fore = "arm" + tag, "elbow" + tag
    shoulder = Vector((s*0.662, 0.0, 1.849))
    elbow = Vector((s*0.875, -0.018, 1.245))
    wrist = Vector((s*0.833, -0.415, 0.849))
    groups_origin[arm], groups_origin[fore] = shoulder, elbow
    _shaft("body", shoulder-X*s*0.187, shoulder, 0.144, IRON)
    _metal(arm, ell(shoulder, 0.204, 3), IRON)
    _plate(arm, shoulder+Z*0.055, (0.411, 0.428, 0.306), 0.086, _aged, 0.045, RY(s*0.30))
    _shaft(arm, shoulder-Y*0.181, shoulder-Y*0.253, 0.096, ENAMEL)
    _bolt(arm, shoulder-Y*0.253, r=0.049)
    # Piston teleskopik ganda, sambungan engsel siku.
    for i in (-1, 1):
        p = shoulder + X*i*0.073
        q = elbow + X*i*0.073
        _shaft(arm, p, p.lerp(q, 0.699), 0.066, ENAMEL)
        _shaft(arm, p.lerp(q, 0.622), p.lerp(q, 0.699), 0.078, EDGE)
        _shaft(arm, p.lerp(q, 0.691), q, 0.044, IRON)
    _shaft(fore, elbow-X*0.174, elbow+X*0.174, 0.128, IRON)
    _shaft(fore, elbow+X*s*0.122, elbow+X*s*0.192, 0.141, _aged)
    _bolt(fore, elbow+X*s*0.192, X*s, 0.063)
    d = (wrist-elbow).normalized()
    _shaft(fore, elbow, wrist, 0.091, RUBBER)
    _turned(fore, elbow, d, [(0.070, 0.080), (0.102, 0.150), (0.132, 0.165),
                              (0.244, 0.168), (0.449, 0.129), (0.468, 0.092)], ENAMEL)
    for t, r in ((0.131, 0.172), (0.398, 0.147), (0.496, 0.112)):
        p = elbow + d*t
        _shaft(fore, p, p+d*0.034, r, _aged)
    # Penjepit bertiga dengan ibu jari di sisi dalam.
    palm = wrist+d*0.086
    _plate(fore, palm, (0.255, 0.179, 0.227), 0.036, _aged, 0.026, RX(-0.75))
    for k in (-1, 0, 1):
        a = palm + Vector((k*0.077, -0.077, -0.061))
        b = a + Vector((k*0.013, -0.099, -0.078))
        c = b + Vector((0, 0.016, -0.101 + abs(k)*0.012))
        for p in (a, b):
            _metal(fore, ell(p, 0.043, 2), RUBBER)
        _shaft(fore, a, b, 0.035, EDGE, 8)
        _shaft(fore, b, c, 0.031, COPPER, 8)
    _metal(fore, tube([palm, palm+Vector((-s*0.148, 0, -0.075)),
                       palm+Vector((-s*0.132, -0.044, -0.194))], [0.050, 0.046, 0.028], 8, n=4), COPPER)


def robot():
    groups_origin["head"] = Z*2.162
    _helmet()
    _boiler()
    _arm(-1, "L")
    _arm(1, "R")
