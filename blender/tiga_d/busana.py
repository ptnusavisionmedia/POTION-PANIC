"""Pola badan, lengan dan kostum tujuh penghuni toko. Arah depan = -Y."""
from pahat import *
from math import sin, cos, pi, tau, sqrt


# Lebar dan kedalaman tiap irisan dari pinggul sampai pangkal leher.
TINGGI = (0, .24, .58, .85, 1.18, 1.43, 1.62, 1.76, 1.87, 1.95)
POLA = {
    "farmer":   ((.62,.60,.55,.57,.65,.69,.73,.68,.44,.17), (.395,.39,.36,.37,.42,.44,.395,.315,.24,.15)),
    "knight":   ((.66,.60,.55,.60,.70,.77,.79,.73,.45,.18), (.39,.37,.36,.41,.47,.46,.41,.34,.26,.15)),
    "witch":    ((.63,.57,.49,.50,.55,.59,.61,.56,.35,.16), (.40,.36,.33,.35,.425,.43,.35,.29,.22,.15)),
    "granny":   ((.71,.69,.68,.69,.71,.68,.67,.59,.37,.18), (.48,.475,.49,.50,.53,.48,.39,.32,.25,.16)),
    "goblin":   ((.61,.58,.54,.53,.57,.61,.66,.63,.40,.19), (.41,.415,.42,.43,.41,.38,.33,.29,.25,.17)),
    "pirate":   ((.66,.62,.60,.61,.68,.74,.77,.70,.44,.17), (.42,.41,.40,.42,.455,.47,.41,.33,.26,.16)),
    "princess": ((.655,.57,.46,.465,.55,.59,.61,.54,.35,.16), (.42,.37,.314,.31,.398,.41,.33,.27,.225,.15)),
}
EMAS = "E4B762"
PERAK = "D1E1F1"
KULIT = "5C3528"
DEPAN = Vector((0, -1, 0))


def bahan(o, warna, jenis=CLOTH, grup="body", kilap=None, cahaya=0):
    c = rgb(warna) if isinstance(warna, str) else warna
    if kilap is None:
        kilap = {METAL: .79, PAINT: .26, SKIN: .14, GLASS: .88, HAIR: .24}.get(jenis, .09)
    return put(grup, paint(o, c, jenis, kilap, cahaya, .16))


def tepi(jalur, warna, r=.012, jenis=METAL, grup="body", n=2):
    return bahan(tube(jalur, r, 7, 1, n), warna, jenis, grup)


def pin(c, r, warna=EMAS, grup="body", jenis=METAL):
    bahan(ell(c, (r, r * .57, r), 2), warna, jenis, grup)


def permata(c, r, warna, bingkai=EMAS, grup="body"):
    bahan(ell(c, (r, r * .36, r * 1.24), 3), bingkai, METAL, grup)
    o = ell(c + DEPAN * (.26 * r), (r * .79, r * .54, r), 2)
    for p in o.data.polygons:
        p.use_smooth = False
    bahan(o, warna, GLASS, grup, .86, .14)


def panel(fn, warna, baris=18, kolom=10, jenis=CLOTH, grup="body", tebal=.014):
    bahan(grid(baris, kolom, fn, thick=tebal), warna, jenis, grup)


def ukuran(series, z):
    i = 0
    while i < len(TINGGI) - 2 and TINGGI[i+1] < z:
        i += 1
    t = max(0, min(1, (z - TINGGI[i]) / (TINGGI[i+1] - TINGGI[i])))
    a, b = series[i:i+2]
    m = .5 * (b - series[max(0, i-1)])
    n = .5 * (series[min(len(series)-1, i+2)] - a)
    return a + (b-a)*t*t*(3-2*t) + t*(1-t)*(m*(1-t)-n*t)


class Pola:
    """Koordinat yang dipakai bersama oleh baju, kerah, dan jahitan."""
    def __init__(self, nama, warna):
        self.nama = nama
        self.lebar, self.dalam = POLA[nama]
        self.lipat = {"knight": .002, "princess": .006, "farmer": .021}.get(nama, .013)
        # Tutup di kedua ujung sehingga kostum bisa dilihat dari bawah atau atas.
        def dasar(u, v):
            p = self(v * tau, (u * 51 - 1) * 1.95 / 49)
            if u in (0, 1):
                p.x = p.y = 0
            return p
        bahan(grid(52, 64, dasar, wrap=True), warna)

    def __call__(self, a, z, lapis=0):
        rx, ry = ukuran(self.lebar, z), ukuran(self.dalam, z)
        x, y = sin(a), -cos(a)
        k = self.lipat * (sin(a*12+z*2) * g(z, .88, .51) + .65*sin(a*7-z*19) * g(z, .62, .33))
        if y < 0:
            # Dada lebih rata di tengah, kain tertarik dari ketiak.
            ry += .046*x*x + .022*g(abs(x), .44, .29)*g(z, 1.39, .24)
            ry += self.lipat * sin(z*29+abs(x)*6) * g(z, 1.32, .25) * g(abs(x), .78, .18)
        return Vector((x*(rx+lapis+k), y*(ry+lapis+k), z))

    def sabuk(self, z, tinggi, warna, lapis=.065, miring=0):
        def pita(u, v):
            a = tau*v
            return self(a, z + miring*sin(a) + tinggi*(u-.5), lapis+.01*sin(pi*u))
        bahan(grid(7, 64, pita, wrap=True, thick=.027), warna, PAINT)
        for u in (.10,.90):
            tepi([pita(u,k/48) for k in range(49)], "B17C49", .008, CLOTH, n=1)
        return pita(.5, 0)

    def selempang(self, awal, akhir, z0, z1, lebar, warna, lapis=.06, jahitan="C58F54"):
        def pita(u,v):
            a = awal + (akhir-awal)*u + (v-.5)*lebar
            return self(a, z0+(z1-z0)*u, lapis+.008*sin(pi*v))
        panel(pita, warna, 28, 7, PAINT, tebal=.021)
        for v in (.08,.92):
            tepi([pita(k/22,v) + DEPAN*.011 for k in range(23)], jahitan, .006, CLOTH)
        return pita


def gesper(c, ukuran_x=.114, ukuran_z=.084, warna=EMAS):
    jalur = [c + Vector((x * ukuran_x, -.02, z * ukuran_z))
             for x,z in ((-1,0),(-1,.8),(-.8,1),(.8,1),(1,.8),(1,-.8),(.8,-1),(-.8,-1),(-1,-.8),(-1,0))]
    tepi(jalur, warna, .019, n=3)
    tepi([c + Vector((x,-.039,0)) for x in (-ukuran_x, .024)], warna, .015)


def tangan(nama, grup, sisi, siku, pergelangan, kulit):
    # Sistem lokal telapak. Sumbu jari mengarah ke bawah, ibu jari ke depan.
    sarung = {"knight": "342F35", "witch": "382337", "pirate": "532F28"}.get(nama)
    skala = {"princess": .84, "granny": .91, "witch": .92, "goblin": 1.03}.get(nama, 1)
    arah = ((pergelangan-siku).normalized() + Vector((-sisi*.27, -.04, -.64))).normalized()
    lebar = arah.cross(Vector((sisi*.64, -.72, 0))).normalized() * -sisi
    atas = arah.cross(lebar).normalized() * sisi
    def titik(x, t, d):
        return pergelangan + (lebar*x + arah*t + atas*d)*skala
    def telapak(u,v):
        a = tau*v
        t = -.09 + .39*u
        r = .088 + .053*g(t,.19,.13)
        r *= min(1, u*9, (1-u)*9)
        return titik(r*cos(a), t, .59*r*sin(a) + .013*g(t,.16,.07))
    potong = [grid(17,18,telapak,wrap=True),
              tube([titik(0,t,0) for t in (-.105,-.04,.066,.14)], [.091,.088,.086,.064],12,.87,3)]
    kuku = []
    for i, panjang in enumerate((.231,.260,.238,.183)):
        x = (i-1.5)*.062
        t = .242 - .024*(i==3)
        lentur = .083 + i*.017
        if nama == "goblin":
            panjang *= 1.20
        if nama in ("witch","princess"):
            lentur *= .62
        garis = [titik(x*(1+.12*u), t+panjang*u, .024-lentur*u*u) for u in (-.17,.17,.53,.78,1)]
        potong.append(tube(garis, [.035,.033,.030,.026,.021], 9, 1, 3))
        kuku.append(garis[-1].lerp(garis[-2], .24)+atas*(.022*skala))
    potong.append(tube([titik(x,t,d) for x,t,d in ((-.055,.10,0),(-.119,.15,-.015),(-.16,.23,-.062),(-.157,.30,-.114))],
                       [.071,.054,.044,.031], 10, 1, 4))
    warna = rgb(sarung) if sarung else kulit
    tangan_jadi = fuse(potong,.009,3,2900)
    bahan(tangan_jadi, lambda co: warna * (.89+.12*g((co-pergelangan).dot(atas), .05, .055)),
          PAINT if sarung else SKIN, grup)
    if not sarung:
        for pos in kuku:
            bahan(ell(pos, Vector((.018,.028,.010))*skala, 2, Matrix((lebar, arah, atas)).transposed()),
                  mix(kulit, rgb("F6DBBA"), .29), SKIN, grup)
    if nama == "knight":
        for i in range(3):
            bahan(ell(titik(0,.065+i*.074,.069), (.129,.061,.028), 3, Matrix((lebar,arah,atas)).transposed()),
                  "8496AA", METAL, grup)


def lengan(nama, kulit, kain, manset):
    # Pusat sendi berimpit dengan kedua ujung kain saat siku ditekuk.
    x, tebal, tekuk = {"farmer": (.732,.257,.59), "knight": (.785,.24,.65),
                      "witch": (.656,.202,.70), "granny": (.701,.253,.61),
                      "goblin": (.676,.223,.68), "pirate": (.772,.25,.55),
                      "princess": (.64,.195,.65)}[nama]
    for sisi, huruf in ((-1, "L"),(1, "R")):
        arm, fore = "arm"+huruf, "elbow"+huruf
        sh = Vector((sisi*x, 0, 1.595))
        el = Vector((sisi*(x+.167), -.047, .832))
        # Perbedaan sikap saat menunggu pesanan, dalam ruang gerak siku.
        lipat = {"farmer": (.04,.11), "knight": (.04,.04), "witch": (.35,.07),
                 "granny": (.27,.24), "goblin": (.06,.28), "pirate": (.17,.055),
                 "princess": (.18,.29)}[nama][sisi==1]
        wr = Vector((sisi*(x+.157-lipat), -tekuk-.32*lipat, .404+.76*lipat))
        groups_origin[arm],groups_origin[fore] = sh,el
        def atas(u,v):
            u = .5-.5*cos(pi*u)
            a = v*tau
            c = sh.lerp(el, 1.5*u-.37)
            c.x -= sisi*.04*g(u,.19,.17)
            r = tebal*(.92+.19*g(u,.25,.17)-.18*g(u,.83,.23))
            r *= sqrt(max(0,1-max(0,1-u*3.7)**2))*min(1,(1-u)*11)
            if nama != "knight":
                r += min(u*8,(1-u)*8,1)*(.014*sin(a*9+u*4)+.018*sin(u*53+a*4)*g(u,.70,.18))
            return c + Vector((r*cos(a), r*sin(a)*1.13, 0))
        bahan(grid(34,28,atas,wrap=True), kain,CLOTH,arm)
        as_siku = (wr-el).normalized()
        horizontal = as_siku.cross(Vector((0,0,1))).normalized()
        normal = horizontal.cross(as_siku)
        def bawah(t,a,r):
            return el.lerp(wr,t) + (horizontal*cos(a) + normal*sin(a))*r
        def lipatan(u,v):
            t = 1.19*u-.19
            a = v*tau
            r = (.122+.062*g(t,.22,.40))*(tebal/.24)**.65
            if nama == "witch":
                r += .093*u*u
            if nama == "farmer":
                r -= .029*u
            elif nama != "knight":
                r += .008*sin(a*8-t*6) + .010*sin(a*3+t*28)*g(t,.32,.41)
            return bawah(t,a,r*min(1,u*10,(1-u)*28))
        bahan(grid(24,24,lipatan,wrap=True), kulit if nama=="farmer" else kain,
              SKIN if nama=="farmer" else CLOTH,fore)
        bahan(ell(el, tebal*.77, 3), kain, CLOTH,fore)
        pelat = nama=="knight"
        if nama=="farmer":
            for i in range(3):
                def gulung(u,v):
                    a = v*tau
                    return bawah(i*.086+.12*u, a, .194+.017*sin(pi*u)+.008*sin(3*a+i))
                panel(gulung, "DFC6A0" if i != 2 else kain, 6, 25, CLOTH,fore,.013)
        else:
            def cuff(u,v):
                a = tau*v
                if pelat:
                    r = .207-.071*u
                elif nama=="witch":
                    r = .201+.042*u
                else:
                    r = .153+.016*sin(pi*u)
                return bawah(1.015-(1-u)*(.77 if pelat else .27),a,r)
            panel(cuff,manset,9,23,METAL if pelat else CLOTH,fore,.019)
            for u in (.05,.96):
                tepi([cuff(u,k/26) for k in range(27)], PERAK if nama=="princess" else EMAS, .012, METAL,fore,n=1)
        if pelat:
            # Pelat pelindung bahu saling menumpuk, tepian disepuh.
            for i in range(3):
                def armure(u,v):
                    a = tau*v
                    t = u*pi*.55
                    r = (.357-.026*i)*sin(t)
                    return sh + Vector((sisi*(.05*i+.014+r*cos(a)), 1.13*r*sin(a),
                                       .097-i*.134+.258*cos(t)-sisi*.26*r*cos(a)))
                panel(armure, ("B7CADD","849BB4","576D8A")[i], 10, 33, METAL,arm,.025)
                tepi([armure(1,k/32) for k in range(33)], EMAS,.017,METAL,arm,n=1)
                for v in (.69,.81):
                    pin(armure(.88,v)+DEPAN*.016,.026,EMAS,arm)
        if nama=="princess":
            def kelopak(u,v):
                a = tau*v
                r = (.275+.022*cos(7*a))*sin(u*2.15)
                return sh + Vector((r*cos(a), r*sin(a)*1.1, .297*cos(u*2.15) - .056*cos(7*a)*u*u))
            panel(kelopak, "B6D7F6",14,43,CLOTH,arm,.018)
            tepi([kelopak(1,k/42) for k in range(43)],PERAK,.013,METAL,arm,n=1)
        tangan(nama, fore, sisi, el, wr, kulit)


def petani(p):
    # Celemek linen rami dari dua potong kain. Pita melingkari pinggang.
    def celemek(u,v):
        a = (v-.5)*(2.84-1.78*u**1.65)
        return p(a, .012+1.26*u-.035*sin(pi*v)*u, .046+.012*sin(a*10+u*2))
    panel(celemek,"485B33",32,31)
    for u in (.95,1):
        tepi([celemek(u,i/18) + DEPAN*.008 for i in range(19)], "A99E62", .009, CLOTH)
    for sisi in (-1,1):
        pita = p.selempang(.425*sisi,1.27*sisi,1.185,1.83,.204,"794429",.069)
        pin(pita(.053,.5)+DEPAN*.025,.043)
        # Lipatan kerah kemeja.
        def kerah(u,v):
            a = (.08+.88*v + .42*u*(1-v))*sisi
            return p(a, 1.943-.348*u+.16*u*v, .046+.044*sin(pi*u))
        panel(kerah,"F5E0BD",11,9)
    for z in (1.36,1.54,1.72):
        pin(p(0,z,.027),.024,"774623",jenis=WOOD)
    c = p.sabuk(.53,.136,"69412D",.081,.032)
    gesper(c)
    # Saku dan bulir gandum terselip di dalamnya.
    def saku(u,v):
        return p(.19+.69*v, .655+u*.29+.052*abs(2*v-1)*(1-u)-.066*v,.087+.027*sin(pi*v))
    panel(saku,"647848",9,12)
    tepi([saku(.92,i/12)+DEPAN*.008 for i in range(13)], "C9B57A", .008, CLOTH)
    for j in range(3):
        a = .39+.104*j
        h = 1.058+.074*(j==1)
        tepi([p(a+.15*u,.87+u*(h-.79),.099) for u in (0,.5,1)], "DEA551",.009,CLOTH)
        for i in range(6):
            k = 1 if i%2 else -1
            x = a+.12+i*.008
            bahan(ell(p(x+.033*k,h+.022*i-.05,.109),(.016,.017,.045),2,RY(k*.55)),
                  "EFC26D" if i%2 else "C98838",WOOD)


def ksatria(p):
    # Pelindung dada beralur, pelat perut bertumpuk, tabard merah di bawah sabuk.
    def zirah(u,v):
        a = tau*v
        z = .69 + u*1.13 + .176*(1-u)*abs(sin(a)) - .068*u*cos(a)
        return p(a,z,.060+.042*g(sin(a),0,.11)+.021*sin(pi*u))
    bahan(grid(30,64,zirah,wrap=True,thick=.026),
          lambda q: mix(rgb("596D88"),rgb("C6D9EA"),(q.z-.76)*.95),METAL)
    for i in range(2):
        def pelat(u,v):
            a = tau*v
            return p(a,.394+i*.13+.169*u+.186*abs(sin(a)),.062+.011*i+.031*(1-u))
        bahan(grid(6,48,pelat,wrap=True,thick=.018),"647895" if i==0 else "758DA9",METAL)
        tepi([pelat(0,k/48) for k in range(49)], "D9AE62", .011,n=1)
    for sisi in (-1,1):
        for i in range(2):
            jalur = [zirah(.48-.11*i+u*(.48+.09*i), sisi*(.019+u*(.14+.063*i))) for u in (0,.23,.46,.72,1)]
            tepi(jalur, EMAS if i==0 else PERAK, [.009,.025,.032,.026,.008],n=5)
        for j in range(3):
            pin(zirah(.24*j+.20,sisi*.181),.021,EMAS)
    # Gorget dan kain di bawahnya menutup pangkal leher.
    def kerah(u,v):
        a = tau*v
        return p(a,1.537+.439*u+.144*sin(a)**2*(1-u),.138-.059*u+.025*sin(pi*u))
    bahan(grid(15,48,kerah,wrap=True,thick=.022),"8F2336")
    for u in (.36,.61,.84):
        tepi([kerah(u,k/36) for k in range(37)], "BC3950",.024,CLOTH,n=2)
    tepi([kerah(0,k/36) for k in range(37)],EMAS,.022,n=2)
    c = p(0,1.322,.143)
    bahan(star(c,.208,.055,8,.58),EMAS,METAL)
    permata(c+DEPAN*.039,.097,"A7122B")
    panel(lambda u,v: p((v-.5)*1.04,.005+.413*u,.033),"9F2133",10,21)
    gesper(p.sabuk(.405,.15,"49312A",.128),.122,.091)


def penyihir(p):
    # Beludru lipit berlapis jubah pendek berkerah tinggi.
    def mantel(u,v):
        a = (v-.5)*tau
        z0 = 1.267+.337*abs(sin(a))**.8
        z = z0+(1.91-z0)*u
        return p(a,z,.064+.024*sin(a*14+u*1.4)+.102*abs(sin(a))**4)
    bahan(grid(18,84,mantel,wrap=True,thick=.026),"54275E")
    for u in (.018,.10):
        tepi([mantel(u,k/72) for k in range(73)], EMAS if u < .05 else "B54F68",.011,n=2)
    def kerah(u,v):
        a=.36+v*(tau-.72)
        r=.28+.232*u*u
        return Vector((sin(a)*r,-cos(a)*r*.78,1.776+(.31+.265*sin(a)**2)*u))
    panel(kerah,"371A46",10,40,tebal=.032)
    tepi([kerah(1,k/44) for k in range(45)],EMAS,.017)
    for sisi in (-1,1):
        def korset(u,v):
            return p(sisi*(.137+1.40*v),.19+1.064*u+.143*sin(pi*v)*u,.035+.012*cos(v*18))
        panel(korset,"3A2034",20,19,PAINT)
        for v in (0,.32,.68):
            tepi([korset(k/18,v) for k in range(19)],"975E42",.012)
        for i in range(4):
            z=.465+.18*i
            pin(p(sisi*.145,z,.055),.023)
            if i != 3:
                tepi([p(sisi*t*.14,z+.09*(1-t),.053) for t in (1,0,-1)],"CB975C",.011,CLOTH)
        # Mata rantai penahan bros bulan.
        for i in range(2):
            tepi([mantel(.23+.094*i+.49*u**2-.28*u,.5+sisi*.17*u)+DEPAN*.019 for u in (0,.18,.34,.53,.74,1)],
                 EMAS, .009, n=4)
    c = p(0,1.475,.115)
    bahan(star(c,.202,.037,6,.65),EMAS,METAL)
    permata(c+DEPAN*.032,.113,"28AE99")
    pin(c+Vector((0,0,-.20)),.034,"F1DA94")
    gesper(p.sabuk(.32,.134,"2F1D2B",.071,.065),.095,.073)


def herbalis(p):
    # Selendang tenun dengan dua ujung menyilang.
    def syal(u,v):
        a = tau*v
        z0 = 1.018+.448*abs(sin(a+.17))+.132*sin(a)
        z = z0*(1-u)+1.986*u
        r = .055+.047*sin(pi*u)+.017*cos(9*pi*u)+.095*sin(a)**4*(1-u)
        return p(a,z,r)
    def rajut(q):
        garis = .5+.5*sin(q.z*125+2*sin(q.x*65))
        return mix(rgb("537964"),rgb("729583"),garis)
    bahan(grid(27,68,syal,wrap=True,thick=.025), rajut)
    for u in (.02,.105,.956):
        tepi([syal(u,i/56) for i in range(57)], "E7C894" if u<.2 else "789C83", .019 if u<.2 else .035,CLOTH)
    for i in range(-10,11):
        pos = syal(0,i/47)
        tepi([pos,pos+Vector((.007,-.019,-.041)),pos+Vector((.015,-.021,-.085-.016*sin(i)))],
             "C3C097",[.012,.018,.011],CLOTH,n=2)
    def lipat(u,v):
        a = -1.14+2.12*v
        z = 1.247+.35*(v-.4)+.39*(v-.4)**2+.34*u
        return p(a,z,.146+.014*cos(5*u*pi))
    panel(lipat,"6B907B",15,37,tebal=.029)
    for u in (0,.10,.93):
        tepi([lipat(u,k/32) for k in range(33)],"CCB585" if u<.11 else "487660",.012,CLOTH)
    c=lipat(.45,.36)+DEPAN*.04
    for i in range(7):
        a=i*tau/7
        bahan(ell(c+Vector((.078*sin(a),0,.078*cos(a))),(.038,.032,.074),2,RY(a)),"F1DEB8")
    pin(c+DEPAN*.038,.062,"B06931")
    # Tali celemek membingkai kain luar.
    panel(lambda u,v: p((v-.5)*(1.58-u*.47),.01+.914*u,.035),"C8855A",22,20)
    for sisi in (-1,1):
        tepi([p(sisi*(.79-u*.235),.01+.914*u,.047) for u in (0,.22,.44,.66,.88,1)],"F3C995",.013,CLOTH,n=4)
    p.sabuk(.775,.13,"753B2B",.061,-.043)
    for z in (.47,.63,.799):
        pin(p(0,z,.094),.036,"DAAA67")


def saudagar(p):
    # Rompi kulit lapis wol, sisi kiri dan kanan sengaja tak seimbang.
    for sisi in (-1,1):
        def rompi(u,v):
            a = sisi*(.254+.41*u**3+v*(2.52-.38*u))
            return p(a,.055+1.758*u+.056*cos(v*pi),.034+.014*sin(v*20+u*4))
        panel(rompi,"573124",25,18,PAINT,tebal=.024)
        tepi([rompi(k/20,0) for k in range(21)],"B37341",.026,PAINT)
        for j in range(5):
            pin(rompi(.414+.106*j,.027)+DEPAN*.012,.021)
    def kerah(u,v):
        a = .32 + v*(tau-.64)
        return p(a,1.744+.308*u,.082+.079*u)
    panel(kerah,"77472A",9,32,PAINT,tebal=.037)
    tepi([kerah(1,k/37) for k in range(38)],"A56C41",.021,PAINT)
    pita = p.selempang(-1.025,1.12,.439,1.811,.467,"804527",.093)
    for h in (.655,.735,.815):
        pin(pita(h,.43)+DEPAN*.026,.033)
    gesper(p.sabuk(.469,.202,"48251B",.122,.029),.125,.092)
    # Sabuk peracik, botol kaca serta sumbat gabus di dalam sarung kulit.
    for i,warna in enumerate(("328F8B","9E3451","E69835")):
        h=.287+.156*i
        c = pita(h,.5)+DEPAN*.085
        bahan(lathe([(.005,-.116),(.09,-.109),(.108,-.042),(.102,.04),(.047,.106),
                     (.045,.135),(.062,.142),(.060,.162),(.01,.163)],20,c),warna,GLASS,cahaya=.16)
        bahan(lathe([(.042,.151),(.046,.209),(.01,.218)],14,c),"C18751",WOOD)
        bahan(lathe([(.104,-.077),(.114,-.062),(.119,.005),(.104,.02)],22,c),"5D3221",PAINT)
        pin(c+Vector((0,-.12,-.029)),.024)
    for sisi in (-1,1):
        c=p(sisi*.78,.316,.156)
        bahan(ell(c,(.157,.11,.186),3),"7C482A",PAINT)
        bahan(ell(c+Vector((0,-.062,.088)),(.162,.092,.102),3),"9C623F",PAINT)
        pin(c+Vector((0,-.15,.054)),.031)


def beo():
    # Burung bertengger di luar kerah kiri, menghadap pemiliknya.
    c = Vector((-.959,-.243,2.023))
    bahan(ell((-.878,-.163,1.782),(.256,.192,.074),3,RY(-.17)),"926839",METAL)
    for sisi in (-1,1):
        tumit = c+Vector((sisi*.071,-.008,-.157))
        for i in (-1,0,1):
            tepi([tumit,tumit+Vector((i*.032,-.04,-.017)),tumit+Vector((i*.042,-.081,-.058))],
                 "9A6942",[.017,.015,.005],PAINT,n=3)
    bahan(ell(c,(.163,.177,.221),4,RY(.22)),lambda q: mix(rgb("0B756E"),rgb("F6B632"),(.06-(q-c).y)*4.7),HAIR)
    for i in range(4):
        bulu = c+Vector((-.13-.021*i,-.024+i*.038,.068))
        ujung = bulu+Vector((-.096,.051,-.38-.052*i))
        bahan(tube([bulu,bulu+Vector((-.064,.014,-.154)),ujung],[.037,.055,.004],8,.72,5),
              ("299D80","126576","24658D","143353")[i],HAIR)
    h = c+Vector((.049,-.027,.195))
    bahan(ell(h,(.162,.145,.153),4),lambda q:mix(rgb("06797A"),rgb("49B982"),(q.z-h.z+.09)*4.4),HAIR)
    mata = h+Vector((.006,-.133,.022))
    bahan(ell(mata,(.08,.024,.059),3),"F8E1BB")
    pin(mata+DEPAN*.021,.033,"201823",jenis=GLASS)
    pin(mata+Vector((-.007,-.041,.012)),.009,"FFF7E4")
    b=h+Vector((.105,-.091,-.008))
    bahan(tube([b,b+Vector((.068,-.021,-.008)),b+Vector((.105,-.03,-.051)),b+Vector((.091,-.039,-.113))],
               [.063,.057,.034,.002],12,.86,4),"392735",PAINT)
    bahan(ell(b+Vector((.025,.005,-.058)),(.065,.046,.043),3),"80503C",PAINT)


def kapten(p):
    # Mantel dua baris kancing di atas kemeja dan dasi renda.
    for sisi in (-1,1):
        def mantel(u,v):
            a = .053+.62*u**3 + v*(2.81-.62*u**3)
            return p(sisi*a, .007+1.858*u, .051+.013*sin(a*12+u))
        panel(mantel,"842838",30,24,tebal=.025)
        tepi([mantel(i/32,0) for i in range(33)], "D79E4F",.017)
        for i in range(5):
            pos=mantel(.326+.115*i,.081)
            pin(pos+DEPAN*.019,.047)
            tepi([pos+DEPAN*.012,mantel(.326+.115*i,.033)],"C38D4D",.01)
        def lapel(u,v):
            a = .145+.41*u+.48*v*u
            return p(sisi*a, .964+.853*u-.174*v*u, .078+.035*sin(pi*v))
        panel(lapel,"492537",15,12)
        tepi([lapel(k/20,1) for k in range(21)], EMAS,.014)
        # Tumpukan bulu kerah dari pangkal tengkuk menuju dada.
        for i in range(18):
            t=i/17
            a=sisi*(.56+1.50*t)
            z=1.616+.269*sin(t*pi*.85)
            awal=p(a,z,.083+.162*t)
            tengah=awal+Vector((sisi*.096,-.090,.016))
            ujung=tengah+Vector((sisi*(.096+.023*cos(i*5)),-.028,-.161-.053*sin(i*2.8)))
            bahan(tube([awal,tengah,ujung],[.083,.078,.002],8,.82,4),
                  ("BB936F","D3AE83","956C57","C09B7A")[i%4],HAIR)
    for i in range(3):
        def dasi(u,v):
            a=(v-.5)*(.31+.17*u+.067*i)
            return p(a,1.963-.18*i-.25*u-.056*sin(pi*v),.041+.059*sin(pi*u)+.021*sin(7*v*pi))
        panel(dasi,"F1DEBC",8,19)
    permata(p(0,1.70,.119),.069,"7A2137")
    p.selempang(1.10,-1.03,.178,1.497,.304,"40272B",.148)
    gesper(p.sabuk(.377,.19,"42252B",.163,-.037),.148,.098)
    beo()


def putri(p):
    # Rok sutra berombak dan korset nila, dihiasi sulur perak.
    def sutra(u,v):
        a=tau*v
        r=.023+(.15+.051*cos(a*14))*(1-u)**1.45
        return p(a,.005+.605*u+.016*(1-u)*cos(7*a),r)
    bahan(grid(14,84,sutra,wrap=True,thick=.014),
          lambda q:mix(rgb("4F75BA"),rgb("BEDEF7"),(.55-q.z)*1.48))
    def korset(u,v,jarak=0):
        a=tau*v
        return p(a,.433+.165*abs(sin(a))*(1-u)+.966*u+.132*u*abs(sin(a))**.6,.048+.035*(1-u)**5+jarak)
    bahan(grid(19,58,korset,wrap=True,thick=.019),
          lambda q:mix(rgb("243B79"),rgb("527AC1"),q.z-.50))
    for u in (0,.065,.944,1):
        tepi([korset(u,k/48,.013) for k in range(49)],PERAK,.013 if u in (0,1) else .008)
    for sisi in (-1,1):
        for a in (.042,.11,.175):
            tepi([korset(k/20,sisi*a*(.64+.49*k/20),.012) for k in range(21)],PERAK,.009)
        for i in range(3):
            def draperi(u,v):
                a = v*1.64
                z=1.346+.388*v**.74+.126*u-.092*i*(.26+.74*sin(pi*v))
                return p(sisi*a,z,.059+.022*i+.041*sin(pi*u))
            panel(draperi,("E0EBFD","ACCDED","85ADE0")[i],7,25)
            tepi([draperi(.06,k/24) for k in range(25)],PERAK,.011)
        for i in range(2):
            tepi([p(sisi*1.68*u,1.587+.23*u**1.3+.055*i,.043) for u in (0,.19,.38,.56,.72,.88,1)],
                 PERAK,.009,n=4)
    c=p(0,1.351,.162)
    bahan(star(c,.176,.036,8,.51),PERAK,METAL)
    permata(c+DEPAN*.033,.092,"348BE1",PERAK)
    for j in range(4):
        pin(p(0,1.055-.148*j,.075),.028,PERAK)


def dress(who, skin):
    buat, warna, lengan_baju, manset = {
        "farmer": (petani,"E7CEA8","EDDBB6","BA9365"),
        "knight": (ksatria,"273346","303A51","829BB8"),
        "witch": (penyihir,"522967","482553","68365C"),
        "granny": (herbalis,"9F4435","B85342","D1A374"),
        "goblin": (saudagar,"D99630","C27F2A","663820"),
        "pirate": (kapten,"D6C19B","842838","492537"),
        "princess": (putri,"EDF1FB","809FD9","C9DAEA"),
    }[who]
    buat(Pola(who, warna))
    lengan(who, skin, lengan_baju, manset)
