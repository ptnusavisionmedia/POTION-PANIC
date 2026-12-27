"""Font "Ramuan": huruf tebal bulat buatan sendiri untuk Potion Panic. Tanpa pustaka tambahan.
python font_ramuan.py <keluaran.ttf>
Tiap huruf digambar sebagai goresan pena; ujungnya membulat seperti tetesan dan bagian bawah sedikit lebih berat.
"""
import math, struct, sys

R = 66.0                      # setengah tebal goresan
B, T, X, D = 62, 638, 456, -150   # garis dasar, puncak, tinggi huruf kecil, ekor (titik tengah goresan)
M = (B + T) / 2
SB = 104                      # jarak sisi (sudah termasuk setengah tebal)


def arc(cx, cy, rx, ry, a0, a1):
    n = max(3, int(abs(a1 - a0) / 9))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def L(*p):
    """Goresan: daftar titik atau busur."""
    out = []
    for item in p:
        out += item if isinstance(item, list) else [item]
    return ("open", out)


def O(cx, cy, rx, ry):
    return ("ring", arc(cx, cy, rx, ry, 0, 360)[:-1])


def dot(x, y, r=1.18):
    return ("dot", (x, y, r))


def poly(points):
    return ("poly", points)


def star(cx, cy, r, inner):
    return [(cx + math.cos(math.pi / 2 + i * math.pi / 5) * (r if i % 2 == 0 else inner),
             cy + math.sin(math.pi / 2 + i * math.pi / 5) * (r if i % 2 == 0 else inner)) for i in range(10)]


XM = (B + X) / 2              # tengah huruf kecil
XR = (X - B) / 2


def bowl(x0, w, cy=XM, ry=XR):
    return O(x0 + w / 2, cy, w / 2, ry)


G = {}


def g(ch, w, *strokes):
    G[ch] = (w, list(strokes))


# ---------- huruf besar
g("A", 400, L((0, B), (200, T), (400, B)), L((80, 236), (320, 236)))
g("B", 340, L((0, B), (0, T), arc(150, 497, 170, 141, 90, -90), (0, 356)), L((0, 356), arc(175, 209, 165, 147, 90, -90), (0, B)))
g("C", 370, L(arc(215, M, 215, 288, 48, 312)))
g("D", 370, L((0, B), (0, T), arc(100, M, 270, 288, 90, -90), (0, B)))
g("E", 300, L((300, T), (0, T), (0, B), (300, B)), L((0, M), (240, M)))
g("F", 300, L((300, T), (0, T), (0, B)), L((0, M), (240, M)))
g("G", 400, L(arc(215, M, 215, 288, 48, 340), (415, 320), (250, 320)))
g("H", 350, L((0, B), (0, T)), L((350, B), (350, T)), L((0, M), (350, M)))
g("I", 0, L((0, B), (0, T)))
g("J", 270, L((270, T), (270, 217), arc(135, 197, 135, 135, 0, -175)))
g("K", 340, L((0, B), (0, T)), L((320, T), (0, 290)), L((115, 390), (340, B)))
g("L", 290, L((0, T), (0, B), (290, B)))
g("M", 450, L((0, B), (10, T), (225, 260), (440, T), (450, B)))
g("N", 370, L((0, B), (0, T), (370, B), (370, T)))
g("O", 430, O(215, M, 215, 288))
g("P", 330, L((0, B), (0, T), arc(160, 479, 170, 159, 90, -90), (0, 320)))
g("Q", 430, O(215, M, 215, 288), L((270, 180), (440, 20)))
g("R", 350, L((0, B), (0, T), arc(165, 485, 170, 153, 90, -90), (0, 332)), L((170, 332), (350, B)))
g("S", 330, L(arc(170, 493, 160, 145, 32, 270), arc(165, 205, 165, 143, 90, -148)))
g("T", 370, L((0, T), (370, T)), L((185, T), (185, B)))
g("U", 360, L((0, T), (0, 240), arc(180, 240, 180, 178, 180, 360), (360, T)))
g("V", 400, L((0, T), (200, B), (400, T)))
g("W", 560, L((0, T), (130, B), (280, 470), (430, B), (560, T)))
g("X", 370, L((10, T), (360, B)), L((360, T), (10, B)))
g("Y", 380, L((0, T), (190, 350), (380, T)), L((190, 350), (190, B)))
g("Z", 340, L((10, T), (330, T), (10, B), (340, B)))
# ---------- huruf kecil
g("a", 300, bowl(0, 290), L((295, X), (300, B)))
g("b", 300, L((0, T + 30), (0, B)), bowl(5, 295))
g("c", 270, L(arc(160, XM, 160, XR, 48, 312)))
g("d", 300, L((300, T + 30), (300, B)), bowl(0, 295))
g("e", 300, L((8, XM), (298, XM), arc(150, XM, 148, XR, 0, 320)))
g("f", 210, L((230, T + 10), arc(160, 560, 90, 90, 80, 180), (70, B)), L((0, X - 20), (190, X - 20)))
g("g", 300, bowl(0, 295), L((300, X), (300, -40), arc(175, -40, 125, 118, 0, -150)))
g("h", 290, L((0, T + 30), (0, B)), L((0, 300), arc(145, 306, 145, 150, 180, 0), (290, B)))
g("i", 0, L((0, X), (0, B)), dot(0, 610))
g("j", 130, L((130, X), (130, -55), arc(40, -55, 90, 95, 0, -130)), dot(130, 610))
g("k", 270, L((0, T + 30), (0, B)), L((245, X), (5, 215)), L((95, 285), (270, B)))
g("l", 60, L((0, T + 30), (0, 150), arc(80, 150, 80, 88, 180, 268)))
g("m", 440, L((0, X), (0, B)), L((0, 330), arc(110, 330, 110, 126, 180, 0), (220, B)), L((220, 330), arc(330, 330, 110, 126, 180, 0), (440, B)))
g("n", 290, L((0, X), (0, B)), L((0, 300), arc(145, 306, 145, 150, 180, 0), (290, B)))
g("o", 310, bowl(0, 310))
g("p", 300, L((0, X), (0, D)), bowl(5, 295))
g("q", 300, L((300, X), (300, D)), bowl(0, 295))
g("r", 220, L((0, X), (0, B)), L((0, 300), arc(150, 306, 150, 150, 180, 62)))
g("s", 250, L(arc(128, 363, 118, 93, 35, 270), arc(125, 166, 125, 104, 90, -145)))
g("t", 230, L((70, 600), (70, 165), arc(170, 165, 100, 103, 180, 300)), L((0, X - 12), (210, X - 12)))
g("u", 290, L((0, X), (0, 215), arc(145, 215, 145, 153, 180, 360)), L((290, X), (290, B)))
g("v", 310, L((0, X), (155, B), (310, X)))
g("w", 460, L((0, X), (110, B), (230, 370), (350, B), (460, X)))
g("x", 290, L((8, X), (282, B)), L((282, X), (8, B)))
g("y", 310, L((0, X), (160, 85)), L((310, X), (125, D + 8), (40, D)))
g("z", 270, L((8, X), (262, X), (8, B), (270, B)))
# ---------- angka
g("0", 340, O(170, M, 170, 288))
g("1", 200, L((0, 505), (150, T), (150, B)), L((20, B), (270, B)))
g("2", 320, L(arc(165, 478, 150, 160, 165, -35), (5, B), (320, B)))
g("3", 310, L(arc(150, 495, 140, 143, 150, -90), (110, 352)), L((110, 352), arc(155, 207, 155, 145, 90, -150)))
g("4", 340, L((250, B), (250, T), (0, 215), (345, 215)))
g("5", 320, L((290, T), (45, T), (25, 372), arc(155, 240, 165, 178, 130, -148)))
g("6", 320, L((265, T), arc(320, 250, 320, 388, 100, 180)), O(162, 242, 158, 180))
g("7", 320, L((0, T), (320, T), (105, B)))
g("8", 320, O(160, 494, 135, 144), O(160, 207, 158, 145))
g("9", 320, L((55, B), arc(0, 450, 320, 388, 280, 360)), O(158, 458, 158, 180))
# ---------- tanda baca
g(" ", 100)
g(".", 0, dot(0, B + 8))
g(",", 30, L((30, B + 20), (0, -55)))
g(":", 0, dot(0, B + 8), dot(0, X - 30))
g(";", 30, L((30, B + 20), (0, -55)), dot(25, X - 30))
g("!", 0, L((0, T), (0, 255)), dot(0, B + 8))
g("?", 270, L(arc(135, 500, 135, 138, 165, -55), (135, 320), (135, 250)), dot(135, B + 8))
g("'", 0, L((0, T + 30), (0, 500)))
g('"', 150, L((0, T + 30), (0, 500)), L((150, T + 30), (150, 500)))
g("-", 190, L((0, 300), (190, 300)))
g("–", 340, L((0, 300), (340, 300)))
g("−", 290, L((0, 320), (290, 320)))
g("+", 310, L((0, 320), (310, 320)), L((155, 165), (155, 475)))
g("=", 290, L((0, 405), (290, 405)), L((0, 235), (290, 235)))
g("×", 260, L((0, 450), (260, 190)), L((260, 450), (0, 190)))
g("*", 220, L((110, 620), (110, 420)), L((20, 570), (200, 470)), L((200, 570), (20, 470)))
g("/", 250, L((0, B - 40), (250, T + 30)))
g("(", 140, L(arc(260, 300, 250, 410, 118, 242)))
g(")", 140, L(arc(-120, 300, 250, 410, 62, -62)))
g("%", 480, O(95, 530, 80, 100), O(385, 170, 80, 100), L((420, T), (60, B)))
g("&", 390, L((390, B), (90, 440), arc(175, 522, 100, 108, 220, -40), (60, 270), arc(160, 180, 150, 120, 140, 340), (390, 300)))
g("…", 440, dot(0, B + 8), dot(220, B + 8), dot(440, B + 8))
g("★", 620, poly(star(310, 330, 370, 180)))
g("☆", 620, L(*(star(310, 325, 300, 160) + [star(310, 325, 300, 160)[0]])))


# ---------------------------------------------------------------- goresan menjadi garis luar
def weight(y):
    return R * (1.10 - 0.17 * min(1.0, max(0.0, y / 700.0)))


def area(c):
    return sum(c[i][0] * c[(i + 1) % len(c)][1] - c[(i + 1) % len(c)][0] * c[i][1] for i in range(len(c))) / 2.0


def cw(c):
    return c if area(c) < 0 else c[::-1]


def ccw(c):
    return c if area(c) > 0 else c[::-1]


def circle(x, y, r, n=18):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def norm(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1.0
    return (-dy / d, dx / d)


def clean(p):
    out = [p[0]]
    for q in p[1:]:
        if math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > 2.0:
            out.append(q)
    return out


def corners(p):
    """Pecah di sudut tajam; sambungannya ditutup oleh ujung bulat."""
    pieces, cur = [], [p[0]]
    for i in range(1, len(p) - 1):
        cur.append(p[i])
        a, b = norm(p[i - 1], p[i]), norm(p[i], p[i + 1])
        if a[0] * b[0] + a[1] * b[1] < math.cos(math.radians(38)):
            pieces.append(cur)
            cur = [p[i]]
    cur.append(p[-1])
    pieces.append(cur)
    return pieces


def side(p, sign, radius):
    out = []
    for i, q in enumerate(p):
        ns = []
        if i > 0:
            ns.append(norm(p[i - 1], q))
        if i < len(p) - 1:
            ns.append(norm(q, p[i + 1]))
        nx, ny = sum(n[0] for n in ns) / len(ns), sum(n[1] for n in ns) / len(ns)
        d = math.hypot(nx, ny) or 1.0
        r = radius[i]
        out.append((q[0] + sign * nx / d * r, q[1] + sign * ny / d * r))
    return out


def cap(end, toward, r, n=8):
    """Setengah lingkaran di ujung goresan, dari sisi kiri ke sisi kanan."""
    a = math.atan2(end[1] - toward[1], end[0] - toward[0])
    return [(end[0] + r * math.cos(a + math.pi / 2 - math.pi * i / n), end[1] + r * math.sin(a + math.pi / 2 - math.pi * i / n)) for i in range(1, n)]


def stroke(p, flare_start, flare_end):
    # titik tambahan di dekat ujung supaya "tetesan" hanya melebar di ujungnya
    p = clean(p)
    dist = [0.0]
    for a, b in zip(p, p[1:]):
        dist.append(dist[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total = dist[-1]
    marks = sorted(set([0.0, total] + dist + [m for m in (40.0, 90.0, total - 90.0, total - 40.0) if 0 < m < total]))
    q, i = [], 0
    for m in marks:
        while i < len(p) - 2 and dist[i + 1] < m:
            i += 1
        u = (m - dist[i]) / max(1e-6, dist[i + 1] - dist[i])
        q.append((p[i][0] + (p[i + 1][0] - p[i][0]) * u, p[i][1] + (p[i + 1][1] - p[i][1]) * u, m))
    radius = []
    for x, y, m in q:
        k = 1.0
        for on, far in ((flare_start, m), (flare_end, total - m)):
            if on and far < 90.0:
                k = max(k, 1.0 + 0.13 * (1.0 - far / 90.0))
        radius.append(weight(y) * k)
    pts = [(x, y) for x, y, _ in q]
    left, right = side(pts, 1, radius), side(pts, -1, radius)
    return cw(left + cap(pts[-1], pts[-2], radius[-1]) + right[::-1] + cap(pts[0], pts[1], radius[0]))


def contours(strokes):
    out = []
    for kind, data in strokes:
        if kind == "dot":
            x, y, k = data
            out.append(cw(circle(x, y, weight(y) * k)))
        elif kind == "poly":
            out.append(cw(data))
            for a, b in zip(data, data[1:] + data[:1]):
                out.append(cw(stroke_fixed([a, b], R * 0.45)))
        elif kind == "ring":
            p = data
            n = len(p)
            outer, inner = [], []
            for i, q in enumerate(p):
                a, b = norm(p[i - 1], q), norm(q, p[(i + 1) % n])
                nx, ny = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                d = math.hypot(nx, ny) or 1.0
                r = weight(q[1])
                outer.append((q[0] - nx / d * r, q[1] - ny / d * r))
                inner.append((q[0] + nx / d * r, q[1] + ny / d * r))
            out.append(cw(outer))
            out.append(ccw(inner))
        else:
            pieces = corners(clean(data))
            closed = math.hypot(data[0][0] - data[-1][0], data[0][1] - data[-1][1]) < 3
            for k, piece in enumerate(pieces):
                out.append(stroke(piece, k == 0 and not closed, k == len(pieces) - 1 and not closed))
    return out


def stroke_fixed(p, r):
    left, right = side(p, 1, [r, r]), side(p, -1, [r, r])
    return left + cap(p[-1], p[-2], r) + right[::-1] + cap(p[0], p[1], r)


# ---------------------------------------------------------------- menulis TTF
def glyf(cons, dx):
    cons = [[(int(round(x + dx)), int(round(y))) for x, y in c] for c in cons]
    if not cons:
        return b"", (0, 0, 0, 0), 0
    xs = [x for c in cons for x, _ in c]
    ys = [y for c in cons for _, y in c]
    box = (min(xs), min(ys), max(xs), max(ys))
    data = struct.pack(">hhhhh", len(cons), *box)
    end = -1
    for c in cons:
        end += len(c)
        data += struct.pack(">H", end)
    data += struct.pack(">H", 0)
    n = sum(len(c) for c in cons)
    data += bytes([0x41]) + bytes([0x01]) * (n - 1)   # 0x40 = goresan boleh bertumpuk
    for axis in (0, 1):
        last = 0
        for c in cons:
            for p in c:
                data += struct.pack(">h", p[axis] - last)
                last = p[axis]
    if len(data) % 4:
        data += b"\0" * (4 - len(data) % 4)
    return data, box, n


def table_sum(b):
    b += b"\0" * ((4 - len(b) % 4) % 4)
    return sum(struct.unpack(">%dI" % (len(b) // 4), b)) & 0xFFFFFFFF


def build(path):
    chars = sorted(G, key=ord)
    glyphs = []                                   # (data, advance, box, titik, kontur)
    notdef = [cw([(60, 0), (380, 0), (380, 660), (60, 660)]), ccw([(120, 60), (320, 60), (320, 600), (120, 600)])]
    d, box, n = glyf(notdef, 0)
    glyphs.append((d, 440, box, n, 2))
    for ch in chars:
        w, strokes = G[ch]
        cons = contours(strokes)
        d, box, n = glyf(cons, SB)
        adv = w + 2 * SB if strokes else w + 140
        if ch in "★☆":
            adv = w + 100
            d, box, n = glyf(cons, 50)
        glyphs.append((d, adv, box, n, len(cons)))

    loca, glyf_data = [0], b""
    for gl in glyphs:
        glyf_data += gl[0]
        loca.append(len(glyf_data))
    count = len(glyphs)
    xmin = min(gl[2][0] for gl in glyphs)
    ymin = min(gl[2][1] for gl in glyphs)
    xmax = max(gl[2][2] for gl in glyphs)
    ymax = max(gl[2][3] for gl in glyphs)
    asc, desc = 860, -240

    head = struct.pack(">IIIIHHqqhhhhHHhhh", 0x00010000, 0x00010000, 0, 0x5F0F3CF5, 0x000B, 1000, 0, 0, xmin, ymin, xmax, ymax, 0, 8, 2, 1, 0)
    hhea = struct.pack(">IhhhHhhhhhhhhhhhH", 0x00010000, asc, desc, 0, max(gl[1] for gl in glyphs), xmin, 0, xmax, 1, 0, 0, 0, 0, 0, 0, 0, count)
    maxp = struct.pack(">IHHHHHHHHHHHHHH", 0x00010000, count, max(gl[3] for gl in glyphs), max(gl[4] for gl in glyphs), 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0)
    hmtx = b"".join(struct.pack(">Hh", gl[1], gl[2][0]) for gl in glyphs)
    loca_data = b"".join(struct.pack(">I", v) for v in loca)

    codes = [ord(c) for c in chars]
    segs = []                                     # (awal, akhir, glyph awal)
    for i, c in enumerate(codes):
        if segs and c == segs[-1][1] + 1:
            segs[-1][1] = c
        else:
            segs.append([c, c, i + 1])
    segs.append([0xFFFF, 0xFFFF, 0])
    sc = len(segs)
    es = int(math.log2(sc))
    sr = 2 * 2 ** es
    sub = struct.pack(">HHHHHHH", 4, 16 + 8 * sc, 0, 2 * sc, sr, es, 2 * sc - sr)
    sub += b"".join(struct.pack(">H", s[1]) for s in segs) + b"\0\0"
    sub += b"".join(struct.pack(">H", s[0]) for s in segs)
    sub += b"".join(struct.pack(">H", ((s[2] - s[0]) if s[0] != 0xFFFF else 1) & 0xFFFF) for s in segs)
    sub += b"\0\0" * sc
    cmap = struct.pack(">HHHHI", 0, 1, 3, 1, 12) + sub

    names = [(1, "Ramuan"), (2, "Regular"), (3, "Ramuan 1.0"), (4, "Ramuan"), (5, "Version 1.0"), (6, "Ramuan-Regular"),
             (0, "Dibuat untuk game Potion Panic")]
    names.sort()
    recs, store = b"", b""
    for nid, text in names:
        raw = text.encode("utf-16-be")
        recs += struct.pack(">HHHHHH", 3, 1, 0x409, nid, len(raw), len(store))
        store += raw
    name = struct.pack(">HHH", 0, len(names), 6 + len(recs)) + recs + store

    avg = sum(gl[1] for gl in glyphs) // count
    os2 = struct.pack(">HhHHHhhhhhhhhhhh10sIIII4sHHHhhhHH", 3, avg, 700, 5, 0, 650, 600, 0, 75, 650, 600, 0, 350, 66, 300, 0,
                      b"\0" * 10, 1, 0, 0, 0, b"PPNC", 0x40, codes[0], min(0xFFFF, codes[-1]), asc, desc, 0, asc, -desc)
    os2 += struct.pack(">IIhhHHH", 1, 0, X + int(R), T + int(R), 0, 32, 1)
    post = struct.pack(">IIhhIIIII", 0x00030000, 0, -100, 80, 0, 0, 0, 0, 0)

    tables = {b"OS/2": os2, b"cmap": cmap, b"glyf": glyf_data, b"head": head, b"hhea": hhea, b"hmtx": hmtx, b"loca": loca_data,
              b"maxp": maxp, b"name": name, b"post": post}
    nt = len(tables)
    es = int(math.log2(nt))
    sr = 16 * 2 ** es
    offset = 12 + 16 * nt
    directory, body = b"", b""
    for tag in sorted(tables):
        data = tables[tag]
        directory += struct.pack(">4sIII", tag, table_sum(data), offset + len(body), len(data))
        body += data + b"\0" * ((4 - len(data) % 4) % 4)
    font = bytearray(struct.pack(">IHHHH", 0x00010000, nt, sr, es, 16 * nt - sr) + directory + body)
    head_at = 12 + 16 * nt + sum((len(tables[t]) + 3) // 4 * 4 for t in sorted(tables) if t < b"head")
    font[head_at + 8:head_at + 12] = struct.pack(">I", (0xB1B0AFBA - table_sum(bytes(font))) & 0xFFFFFFFF)
    with open(path, "wb") as f:
        f.write(font)
    print("SELESAI", count, "glyph", len(font), "byte")


build(sys.argv[-1])
