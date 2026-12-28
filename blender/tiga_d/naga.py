"""Naga giok. Satuan dan orientasi mengikuti panggung toko. Sumbu -Y menghadap kamera."""
from pahat import *
from math import sin, cos, tau, pi, atan2, sqrt
from mathutils.bvhtree import BVHTree


def dragon():
    skull = Vector((0, -0.12, 2.75))
    groups_origin["head"] = Vector((0, 0.02, 2.20))
    jade, pine, dusk = map(rgb, ("118452", "052D29", "022533"))
    turquoise, gold, ivory = map(rgb, ("44CA86", "D67A22", "FFF0C5"))
    dark, copper = rgb("030510"), rgb("852F0A")

    def add(mesh, col, group="head", gloss=0.18, mat=PAINT, glow=0.0):
        put(group, paint(mesh, col, mat, gloss, glow, 0.065))

    def skin(p):
        # Bercak lumut di atas lapisan hijau tua.
        grain = noise.noise(p * 25.0)
        return mix(pine, jade, 0.62 + 0.72 * noise.noise(p * 4.5)) * (1 + 0.22 * grain)

    def h(x, y, z):
        return skull + Vector((x, y, z))

    def spike(path, width, group="head", count=14, length=5):
        """Tanduk meruncing. Penampang bertirus beralur dengan garis pertumbuhan melingkar."""
        pts = smooth_path([Vector(p) for p in path], length)

        def surface(u, v):
            i = round(u * (len(pts) - 1))
            axis = (pts[min(i + 1, len(pts)-1)] - pts[max(0, i - 1)]).normalized()
            a = Vector((1, 0, 0)).cross(axis).normalized()
            b = axis.cross(a)
            q = tau * v
            r = width * (1-u) ** 0.86 * (1 + 0.076 * cos(5*q + 2*u) + 0.082 * cos(8*tau*u) * (1-u))
            return pts[i] + (cos(q) * a + sin(q) * b) * r

        def horn_color(p):
            t = min(1, (p - pts[0]).length / (pts[-1] - pts[0]).length)
            return mix(mix(copper, gold, t * 1.6), ivory, (t - 0.56) * 2.5) * (1 - 0.28 * g(t, 0.25, 0.025))

        add(grid(len(pts), count, surface, wrap=True), horn_color, group, 0.38)

    def scute(p, end, width, color, group="head", outward=(0, -1, 0)):
        """Sisik cembung, pangkal lebar dan ujung berjumbai."""
        axis = end - p
        tangent = axis.normalized().cross(Vector(outward)).normalized()
        normal = tangent.cross(axis).normalized()

        def relief(u, v):
            x = 2 * v - 1
            span = sin(pi * u ** 0.68)
            return p + axis * u + width * span * (x * tangent + normal * (0.55 * (1 - abs(x)) - 0.12))

        def shade(p0):
            t = (p0 - p).dot(axis) / axis.length_squared
            return mix(color * 0.66, color * 1.18, t)
        add(grid(7, 7, relief), shade, group, 0.32)

    def armor(mesh, rows, group, base):
        """Proyeksi sisik ke kontur permukaan agar tepinya menyatu dengan kulit."""
        tree = BVHTree.FromPolygons([v.co for v in mesh.data.vertices], [p.vertices[:] for p in mesh.data.polygons])
        for center, width, length, tilt, color in rows:
            side = Vector((cos(tilt), 0, sin(tilt)))
            down = Vector((sin(tilt), 0, -cos(tilt)))

            def surface(u, v):
                x = 2*v-1
                p = center + down * ((u-0.5)*length) + side * (x*width*sin(pi*u**0.66)**0.81)
                top = sin(pi*u)**0.63 * (1-abs(x)**1.5)
                n = tree.ray_cast((p.x, -2, p.z), (0, 1, 0))[0]
                if n is None:
                    raise ValueError(f"Sisik di luar permukaan {group}: {p}")
                return n + Vector((0, 0.004-width*0.43*top, 0))

            def tint(p):
                t = (p-center).dot(down)/length + 0.5
                return mix(base*0.43, color, t * 1.55)
            add(grid(6, 7, surface), tint, group, 0.29)

    # Tulang belakang melengkung dari panggul melalui bahu ke tengkuk.
    # Setiap ruas menentukan ketinggian, pusat Y dan dua jari-jari.
    spine = [(0.08, 0.32, 0, 0), (0.18, 0.30, 0.44, 0.54), (0.50, 0.18, 0.58, 0.63),
             (0.91, 0.08, 0.53, 0.56), (1.34, 0.025, 0.49, 0.50), (1.59, 0.05, 0.53, 0.50),
             (1.80, 0.12, 0.46, 0.42), (2.03, 0.15, 0.32, 0.35), (2.26, 0.10, 0.28, 0.31),
             (2.54, -0.04, 0.30, 0.34), (2.64, -0.06, 0, 0)]
    rings = smooth_path([Vector(v) for v in spine], 7)

    def body_at(u, a, delta=0):
        t = max(0, min(u, 1)) * (len(rings)-1)
        k = min(int(t), len(rings)-2)
        z, y, w, d = rings[k].lerp(rings[k+1], t - k)
        return Vector(((w+delta) * sin(a), y - (d + delta) * cos(a), z))

    add(grid(len(rings), 68, lambda u, v: body_at(u, tau*v), wrap=True), skin, "body")
    for i in range(14):
        # Pelat perut saling menimpa dari leher hingga panggul.
        u0 = 0.13 + i * 0.057

        def plate(u, v):
            a = 2 * v - 1
            dip = 1 - a*a
            return body_at(u0 + u * 0.069 - 0.028 * dip, 0.705 * a, 0.01 + 0.035 * (1-u) * dip)

        add(grid(6, 19, plate), lambda p: mix(gold, ivory, 0.76 - abs(p.x) * 2.35), "body", 0.26)
    for side in (-1, 1):
        for i in range(10):
            u = 0.26 + 0.062 * i
            scute(body_at(u, side * 0.72, 0.015), body_at(u-0.07, side*0.90, 0.018),
                  0.082, gold if i % 4 == 0 else turquoise * 0.73, "body", (side, -1, 0))
    for i in range(7):
        p = body_at(0.36 + i * 0.081, pi, -0.045)
        spike([p, p + Vector((0, 0.12, 0.06)), p + Vector((0, 0.20, 0.18))], 0.084, "body", 9, 3)

    # Ekor yang merangkul kaki kiri naga.
    tail = [(0, 0.60, 0.45), (0.50, 0.96, 0.29), (1.02, 0.55, 0.21),
            (1.11, -0.24, 0.15), (0.87, -0.71, 0.135), (0.36, -0.86, 0.14), (0.12, -0.83, 0.27)]
    add(tube(tail, [0.38, 0.26, 0.19, 0.145, 0.11, 0.075, 0.044], 20, n=8), skin, "body")
    spike([(0.148, -0.842, 0.252), (0.087, -0.81, 0.303), (-0.018, -0.78, 0.39),
           (-0.025, -0.73, 0.52)], 0.048, "body", 10, 4)
    for p in smooth_path([Vector(p) for p in tail], 3)[4:17:2]:
        spike([p, p + Vector((0.018, 0, 0.12)), p + Vector((0.035, 0, 0.20))],
              0.07, "body", 8, 3)

    def foot(group, center, side, forward, r):
        """Tiga jari beruas, satu taji samping dan kuku melengkung."""
        c = Vector(center)
        add(ell(c, (0.18*r, 0.20*r, 0.11*r), 3, RX(forward)), skin, group)
        for j in (-1, 0, 1):
            a = c + RX(forward) @ Vector((side*j*0.094, -0.06, 0)) * r
            b = a + RX(forward) @ Vector((side*j*0.036, -0.12, 0.024)) * r
            t = b + RX(forward) @ Vector((side*j*0.014, -0.083 + 0.031*abs(j), -0.039)) * r
            add(tube([a, b, t], [0.075*r, 0.062*r, 0.050*r], 10, n=3), jade, group)
            spike([t, t + Vector((0, -0.074, -0.008))*r, t + Vector((0, -0.12, -0.066))*r], 0.047*r, group, 9, 4)
        t = c + Vector((-side*0.124, 0.04, 0.049))*r
        spike([t, t + Vector((-side*0.07, -0.010, -0.007))*r,
               t + Vector((-side*0.086, -0.07, -0.076))*r], 0.058*r, group, 9, 3)

    for s, tag in ((-1, "L"), (1, "R")):
        # Kaki belakang tertekuk, tungkai depan mencengkeram tepi meja.
        thigh = ell((s*0.53, 0.12, 0.55), (0.37, 0.46, 0.54), 4, RX(0.54))
        add(thigh, skin, "body")
        armor(thigh, [(Vector((s*(0.67+j*0.092), 0, 0.69-i*0.105-0.032*j)), 0.055, 0.135,
                       s*0.21, gold*0.81 if i==1 and j==1 else jade*1.21)
                      for j in (-1,0,1) for i in range(4)], "body", jade)
        add(tube([(s*0.65, -0.01, 0.66), (s*0.72, 0.17, 0.24), (s*0.69, -0.20, 0.14)],
                 [0.21, 0.17, 0.12], 14, n=5), skin, "body")
        foot("body", (s*0.65, -0.34, 0.134), s, 0, 1.17)
        shoulder, elbow = Vector((s*0.406, -0.02, 1.65)), Vector((s*0.73, 0.04, 1.21))
        wrist = Vector((s*0.59, -0.43, 1.09))
        arm, fore = "arm" + tag, "elbow" + tag
        groups_origin[arm], groups_origin[fore] = shoulder, elbow
        add(tube([shoulder, (s*0.57, -0.032, 1.51), elbow], [0.212, 0.180, 0.119], 18, n=6), skin, arm)
        add(ell(shoulder, (0.21, 0.217, 0.242), 3), skin, arm)
        for i in range(3):
            p = shoulder + Vector((s*(0.058+i*0.078), -0.176, 0.143-i*0.146))
            scute(p, p + Vector((s*0.135, 0.018, -0.223)), 0.102, gold if i == 0 else jade, arm)
        add(tube([elbow, (s*0.72, -0.18, 1.17), wrist, (s*0.55, -0.50, 1.018)],
                 [0.135, 0.135, 0.091, 0.085], 16, n=5), skin, fore)
        for k in range(3):
            c = Vector((s*(0.734-0.057*k), -0.239-0.11*k, 1.285-0.046*k))
            scute(c, c+Vector((-s*0.066,-0.146,-0.093)), 0.083,
                  gold if k==2 else turquoise*0.62, fore, (s*0.6,-0.2,1))
        e = elbow + Vector((0, 0.01, 0.03))
        spike([e, e + Vector((s*0.085, 0.09, 0.015)), e + Vector((s*0.13, 0.19, 0.095))], 0.074, fore)
        foot(fore, (s*0.55, -0.52, 1.02), s, 0.73, 0.83)

    def web(origin, rays, group, width):
        """Selaput di antara jari sayap dan kipas insang, dengan tepi cekung dan lipatan."""
        for a, b in zip(rays, rays[1:]):
            def membrane(u, v):
                billow = sin(pi * v)
                p = origin.lerp(a.lerp(b, v), u * (1 - 0.20 * billow))
                p.y += width * billow * (0.85 * sin(pi*u) + 0.11 * sin(5*pi*v) * u)
                return p

            def iridescence(p):
                vec = p - origin
                u = min(1.0, vec.length / ((a+b)*0.5 - origin).length)
                fleck = noise.noise(p*13) * 0.085
                return mix(mix(rgb("33101E"), rgb("B43F16"), u), gold, (u - 0.58) * 2) * (0.94 + fleck)

            add(grid(16, 13, membrane, thick=0.009), iridescence, group, 0.22)
        for p in rays:
            add(tube([origin, p], [width*0.31, 0.004], 9, n=6), pine, group)

    for s in (-1, 1):
        root, elbow = Vector((s*0.28, 0.32, 1.54)), Vector((s*0.82, 0.61, 1.96))
        wrist = Vector((s*1.09, 0.49, 2.72))
        rays = [Vector((s*x, y, z)) for x, y, z in [(1.39, 0.82, 2.24), (1.397, 1.07, 1.58),
                (1.16, 1.15, 0.99), (0.64, 0.96, 0.78), (0.32, 0.46, 1.06)]]
        web(wrist, rays + [elbow], "body", 0.139)
        add(tube([root, elbow, wrist, (s*1.30, 0.61, 2.56), rays[0]],
                 [0.128, 0.096, 0.062, 0.043, 0.005], 16, n=6), skin, "body")
        spike([wrist, wrist + Vector((0, -0.034, 0.14)), wrist + Vector((s*0.08, -0.08, 0.22))], 0.062, "body")

    # Tempurung, pangkal tanduk, tulang hidung dan tulang pipi menjadi satu.
    bones = [ell(h(0, 0.055, 0.03), (0.581, 0.527, 0.471)),
             ell(h(0, -0.385, -0.057), (0.224, 0.316, 0.311), 4, RX(-0.54))]
    for s in (-1, 1):
        bones += [ell(h(s*0.32, -0.215, -0.127), (0.24, 0.244, 0.213)),
                  ell(h(s*0.31, 0.07, 0.31), (0.169, 0.231, 0.185))]
    cranium = fuse(bones, 0.014, 5, 10500)

    def face_color(p):
        x, y, z = p - skull
        t = g(abs(x), 0.293, 0.19) * g(z, 0.058, 0.18) * g(y, -0.425, 0.176)
        return mix(mix(skin(p), turquoise, g(z, -0.24, 0.13) * 0.52), dusk, t)
    add(cranium, face_color)
    for k in range(5):
        a = 1.23 + k * 0.43
        p = h(0, 0.055-0.363*cos(a), 0.381*sin(a)+0.03)
        spike([p, p + Vector((0, 0.104, 0.226-k*0.018)), p + Vector((0, 0.29, 0.29-k*0.036))],
              0.125-k*0.013, count=12, length=6)
    plates = [(h(0,0,0.394-0.103*k), 0.089-k*0.008, 0.168-k*0.013, 0,
               [gold, jade*1.4, turquoise*0.76, jade, jade, jade][k]) for k in range(6)]
    for s in (-1, 1):
        for j in (1,2,3):
            for k in range(5 if j == 1 else 2):
                plates.append((h(s*(0.118*j-0.009*k),0,0.37-k*0.085-0.017*j), 0.064, 0.129,
                               s*0.30, jade*(1.17 if k%2 else 0.89)))
        for j in (0,1,2):
            for k in range(3):
                plates.append((h(s*(0.348+0.063*j-0.022*k),0,-0.073-0.057*k-0.028*j),
                               0.049, 0.107, s*0.60, gold if k==1 else turquoise*0.79))
    armor(cranium, plates, "head", jade)

    for s, tag in ((-1, "L"), (1, "R")):
        spike([h(s*x, y, z) for x,y,z in [(0.30, 0.09, 0.33), (0.438, 0.13, 0.528), (0.574, 0.26, 0.74),
               (0.561, 0.49, 0.90), (0.473, 0.66, 1.04)]], 0.158, count=18, length=9)
        web(h(0.41*s, -0.14, -0.052), [h(s*x, y, z) for x,y,z in [
            (0.57, 0.16, 0.22), (0.90, 0.32, 0.33), (0.88, 0.34, -0.01), (0.741, 0.29, -0.279),
            (0.53, 0.18, -0.386)]], "head", 0.091)
        spike([h(s*0.48,-0.119,-0.08), h(s*0.601,-0.102,-0.109), h(s*0.698,0.048,-0.18)], 0.064)

        # Bola mata dengan limbus gelap dan pupil sempit yang mengikuti lengkung kornea.
        c = h(s*0.302, -0.421, 0.052)
        r = 0.136
        add(ell(c, r), dark, gloss=0.23)
        axis = Vector((-0.043*s, -1, 0.02)).normalized()
        horizontal = Vector((1, -0.043*s, 0)).normalized()
        vertical = axis.cross(horizontal)

        def cornea(x, z, depth=0.0):
            return c + (x*horizontal + z*vertical + sqrt(max(0.0, 1 - x*x-z*z))*axis) * (r+depth)

        def iris(p):
            x, z = (p-c).dot(horizontal)/r, (p-c).dot(vertical)/r
            radius = math.hypot(x,z)
            angle = atan2(z,x)
            color = mix(rgb("FFF05C"), rgb("FF690B"), z*1.2+0.45) * (0.87 + 0.115 * cos(angle*33+radius))
            return mix(color, copper*0.34, (radius-0.58)*6.0)
        add(grid(11, 64, lambda u,v: cornea(0.78*u*cos(tau*v), 0.78*u*sin(tau*v), 0.001), wrap=True),
            iris, gloss=0.23, glow=0.24)
        add(grid(17, 11, lambda u,v: cornea((2*v-1)*0.268*sin(pi*u)**0.84, 1.37*(u-0.5), 0.003)),
            dark*0.5, gloss=0.05)
        for x,z,w in ((-0.24,0.26,0.020), (0.19,-0.28,0.008)):
            # Kilau diproyeksikan langsung ke kornea supaya tetap tertutup saat mengedip.
            def gleam(u, v):
                return cornea(x + u*w/r*cos(tau*v), z + u*w/r*sin(tau*v), 0.0045)
            add(grid(3, 12, gleam, wrap=True), rgb("FFFFEB"), gloss=0.5, glow=0.95)

        # Kedipan diputar di pusat bola mata. Tonjolan supraorbital mengikuti ekspresi.
        lid, brow = "lid"+tag, "brow"+tag
        groups_origin[lid] = c
        groups_origin[brow] = c + Vector((0, 0, 0.136))

        def eyelid(u, v):
            a, b = v * tau, u*pi/2
            return c + Vector((cos(a)*cos(b), sin(a)*cos(b), sin(b))) * (r + 0.011)
        add(grid(11, 32, eyelid, wrap=True), skin, lid)
        add(tube([eyelid(0, i/24) for i in range(12, 25)], 0.009, 7, n=2), pine*0.45, lid)
        ridge = [h(s*x, y, z) for x,y,z in [(0.138,-0.497,0.184), (0.253,-0.492,0.213),
                 (0.404,-0.426,0.218), (0.53,-0.278,0.238), (0.62,-0.12,0.27)]]
        add(tube(ridge, [0.025, 0.059, 0.068, 0.05, 0.004], 12, 0.83, 5), pine, brow)
        add(tube([p + Vector((0,-0.03,0.033))*scale for p,scale in zip(ridge, (0.5,1,1,1,0.06))], [0.003,0.015,0.02,0.019,0.003],
                 9, n=4), gold, brow)
        def lower(u, v):
            a = pi * v
            return c + Vector((cos(a), -cos(u)*sin(a), -sin(u)*sin(a))) * (r + 0.005)
        add(grid(8, 24, lambda u,v: lower(0.64 + u*1.62, v)), skin)
        line = [lower(0.64, v/8) for v in range(9)]
        add(tube(line, [0.004,0.009,0.014,0.016,0.017,0.016,0.014,0.009,0.004], 10, n=3), jade)

    # Dua rahang mengapit rongga mulut. Saat bersorak dagu membuka hingga 0,15 satuan.
    for state, smile, gap in (("idle", 0.052, 0.021), ("happy", 0.112, 0.153), ("angry", -0.048, 0.077)):
        mouth = "mouth_" + state

        def jaw(u, v, bottom=False):
            a = tau * v
            radius = cos(u*pi/2) ** 0.69
            x = (0.347 if bottom else 0.368) * sin(a) * radius
            y = -0.508 - (0.372 if bottom else 0.396) * cos(a) * radius
            z = -0.224 + smile * (1 - max(0, cos(a)) ** 3) * (1-u)
            if bottom:
                z -= gap * max(0, cos(a)) + 0.145 * sin(u*pi/2)
            else:
                z += (0.232 + 0.039 * g(abs(x),0.14,0.079)) * sin(u*pi/2)
                # Leher lubang hidung dibentuk dari permukaan moncong.
                ridge = g(abs(x), 0.139, 0.087) * g(z, -0.064, 0.065) * g(y, -0.816, 0.128)
                y -= ridge * 0.052
                z += ridge * 0.020
            return h(x,y,z)

        def muzzle(p):
            x,y,z = p-skull
            return mix(mix(skin(p), turquoise, g(z, -0.12, 0.16)*0.62), ivory, g(z, -0.208, 0.04)*0.27)
        add(grid(19, 64, jaw, wrap=True), muzzle, mouth)
        add(grid(11, 48, lambda u,v: jaw(u, v, True), wrap=True), ivory*0.93, mouth)
        add(grid(6, 48, lambda u,v: jaw(0, v).lerp(jaw(0,v,True), u), wrap=True),
            rgb("401927"), mouth, 0.07)
        if state == "happy":
            add(ell(h(0,-0.777,-0.345), (0.17,0.123,0.053), 3), rgb("E5666B"), mouth)
        for s in (-1,1):
            for angle, size in ((0.094, 0.097), (0.151, 0.055)):
                t = jaw(0, s*angle)
                add(tube([t+Vector((0,0,0.015)), t+Vector((s*0.003,-0.013,-size*0.41)),
                          t+Vector((s*0.006,0.004,-size))], [size*0.31, size*0.23,0.002], 10, n=4),
                    ivory, mouth, 0.32)

    for s in (-1, 1):
        p = h(s*0.137, -0.866, -0.054)
        rot = RZ(s*0.41) @ RX(-0.51) @ RY(-s*0.49)
        add(ell(p, (0.053,0.021,0.027), 3, rot), dusk * 0.19)
        rim = [p + rot @ Vector((cos(pi*t/8)*0.057, 0, sin(pi*t/8)*0.032)) for t in range(9)]
        add(tube(rim, [0.004,0.012,0.019,0.021,0.021,0.019,0.015,0.010,0.004], 8, n=2), jade)
