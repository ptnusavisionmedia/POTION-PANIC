"""Pahat wajah. Penampang tengkorak, profil dan jaringan lunak diukur dari garis mata."""
from pahat import *
from math import cos, sin, sqrt, exp, pi, tau, atan2


# Lebar di dagu, rahang, pipi dan pelipis. Kedalaman di dagu, mulut, mata dan dahi.
# Hidung = panjang, proyeksi, setengah lebar cuping, lengkung, deviasi sumbu.
# Mata = jarak dari sumbu, setengah lebar, bukaan, sudut luar, radius iris.
# Mulut = tinggi di bawah mata, setengah lebar, bibir atas dan bawah, senyum, miring.
class Study:
    def __init__(self, complexion, iris, hair, lips, span, jaw, profile, nose, eye, brow, mouth, age, cheek, orbit):
        self.skin, self.iris, self.hair, self.lip = map(rgb, (complexion, iris, hair, lips))
        self.span, self.jaw, self.profile = span, jaw, profile
        self.nose, self.eye, self.brow, self.mouth = nose, eye, brow, mouth
        self.age, self.cheek, self.orbit = age, cheek, orbit


STUDY = {
    "farmer": Study("D78D5D","52704A","533321","9B4D3D",
        (.602,.664), (.230,.385,.456,.424), (.438,.451,.432,.414),
        (.223,.121,.105,-.018,-.005), (.185,.100,.072,.008,.043), (.105,.024,.027),
        (.363,.163,.024,.035,.025,.009), .30,.054,.039),
    "knight": Study("A96040","7F491F","281820","75362C",
        (.649,.662), (.289,.438,.466,.454), (.500,.479,.451,.418),
        (.258,.156,.110,.003,.004), (.188,.099,.061,-.002,.042), (.087,.032,.012),
        (.392,.167,.029,.045,.001,-.004), .24,.035,.051),
    "witch": Study("D39980","94BBA8","BBB4BA","84334E",
        (.671,.638), (.161,.295,.435,.397), (.476,.436,.428,.423),
        (.283,.190,.081,.041,.012), (.168,.099,.062,.023,.040), (.115,.016,.047),
        (.411,.148,.019,.024,.014,.018), .89,.059,.048),
    "goblin": Study("869355","E59B31","352D25","594538",
        (.532,.594), (.174,.348,.531,.467), (.458,.493,.433,.389),
        (.199,.229,.129,.040,-.018), (.226,.121,.092,.032,.059), (.112,.036,.031),
        (.324,.232,.022,.035,.043,-.017), .50,.061,.041),
    "granny": Study("E3AD8A","81532D","B7B1A5","AD6655",
        (.568,.644), (.244,.385,.445,.413), (.394,.420,.425,.419),
        (.213,.112,.097,-.006,.003), (.184,.093,.058,-.011,.041), (.106,.016,.026),
        (.332,.151,.018,.026,.025,-.003), 1.0,.070,.032),
    "pirate": Study("AB6549","48959A","4C251D","813932",
        (.629,.614), (.265,.409,.479,.448), (.471,.465,.455,.410),
        (.233,.169,.112,.024,-.018), (.195,.099,.056,.003,.041), (.084,.036,.028),
        (.376,.181,.020,.032,.012,.020), .69,.042,.058),
    "ghost": Study("ADD7EC","45749F","789EC8","597DA5",
        (.493,.650), (.150,.301,.414,.418), (.336,.375,.387,.409),
        (.162,.066,.065,-.012,0), (.171,.117,.112,-.017,.067), (.133,.012,.027),
        (.269,.093,.015,.021,-.006,.0), .0,.060,.018),
    "princess": Study("BD795B","46677C","211B2C","9B3645",
        (.599,.667), (.170,.311,.419,.403), (.428,.446,.425,.427),
        (.228,.118,.080,-.010,.002), (.178,.107,.076,.019,.046), (.114,.019,.034),
        (.358,.140,.034,.046,.010,.002), .0,.044,.033),
}


def sat(t):
    return min(1., max(0., t))


def ease(t):
    t = sat(t)
    return t*t*(3-2*t)


def spline(knots, z):
    if z <= knots[0][0]:
        return knots[0][1]
    for j in range(1, len(knots)):
        if z > knots[j][0]:
            continue
        z0, a = knots[j-1]
        z1, b = knots[j]
        zl, prev = knots[max(0,j-2)]
        zr, nxt = knots[min(j+1,len(knots)-1)]
        t = (z-z0)/(z1-z0)
        return a + (b-a)*ease(t) + (z1-z0)*t*(1-t)*((1-t)*(b-prev)/(z1-zl) - t*(nxt-a)/(zr-z0))
    return knots[-1][1]


class Portrait:
    def __init__(self, who):
        self.who = who
        self.__dict__.update(vars(STUDY[who]))
        self.z = {"granny":2.655, "goblin":2.660, "ghost":2.66}.get(who, 2.75)
        self.ember = .36 if who == "ghost" else 0.
        self.female = who in ("witch", "granny", "princess")
        chin, angle, cheeks, temple = self.jaw
        j, m, o, f = self.profile
        self.width = [(-1,0),(-.971,chin*.57),(-.90,chin),(-.676,angle),(-.422,cheeks*.94),
                      (-.19,cheeks),(.06,temple*.993),(.33,temple),(.61,temple*.90),
                      (.84,temple*.625),(.958,temple*.34),(1,0)]
        self.plane = [(-1,j-.13),(-.963,j-.031),(-.88,j),(-.756,(j+m)/2-.020),
                      (-.60,m),(-.384,(m+o)/2),(-.15,o),(.126,o+.011),
                      (.45,f),(.70,f*.87),(.86,f*.61),(.976,.104),(1,-.032)]
        self.back = [(-1,-j+.13),(-.955,-.083),(-.88,.013),(-.70,.193),(-.43,.379),
                     (-.19,.503),(.23,.558),(.53,.506),(.81,.351),(.965,.167),(1,.032)]

    def section(self, z):
        t = z / self.span[int(z > 0)]
        return (spline(self.width,t), spline(self.plane,t), spline(self.back,t), 2.0+.39*g(t,-.08,.66))

    def nasal(self, x, z):
        length, height, wing, bridge, skew = self.nose
        u = -z / length
        x -= skew * g(u,.78,.51)
        span = .043 + .18*wing + .022*g(u,-.14,.28) - .012*g(u,.50,.27)
        shaft = (height*.80*ease((u+.39)/1.33) + bridge*g(u,.55,.34))*(1-ease((u-.80)/.41))
        tip = (.55*height)*g(u,.91 + bridge*1.4,.193)
        a = abs(x)
        return (shaft*g(x,0,span*1.24) + tip*g(x,0,wing*.56)
                + .051*g(a,wing*.71,wing*.34)*g(u,1.002,.155)
                - .017*g(a,wing*.55,wing*.208)*g(u,1.087,.065)
                + .019*g(x,0,.018)*g(u,1.108,.10))

    def relief(self, x, z):
        a = abs(x)
        e, w, h, tilt, _ = self.eye
        mz, mw = self.mouth[:2]
        nz, _, wing = self.nose[:3]
        # Tulang pipi, pelipis dan pinggiran rongga mata.
        d = .018*g(a,.281,.107)*g(z,-.118,.144) - .012*g(a,.35,.089)*g(z,.049,.118)
        d += self.cheek * g(a,.224,.129)*g(z,-.164-.060*self.age,.127)
        d += (.022+self.orbit*.3)*g(a,e,.157)*g(z,self.brow[0]-.020+.011*sin(16*a),.069)
        d -= self.orbit * g(a,e,.111)*g(z,tilt*(a-e)/w,.062)
        d += .026*g(a,0,.054)*g(z,.086,.10)
        d += .016*g(a,e,.101)*g(z,-h*.5-.033,.025)*self.age
        if a < .31:
            d += self.nasal(x,z)
            d += .013*g(x,0,.126)*g(z,-mz+.01,.091)
            d += .0075*g(a,.022,.014)*g(z,-mz+.058,.043)
            d -= .010*g(a,0,.045)*g(z,-mz-.074,.021)
            d += .014*g(a,0,.076)*g(z,-self.span[0]*.86,.056)
            u = sat((-z-nz+.03)/(mz-nz+.07))
            d -= (.007+.020*self.age)*g(a,wing+.016+(mw-wing+.020)*math.sin(1.65*u),.018)*g(z,-mz+.055,.109)
        d += .015*self.age*g(a,.201,.07)*g(z,-.387,.088)
        if self.who in ("witch","pirate","knight"):
            d -= .027*g(a,.313,.078)*g(z,-.282,.119)
        return d

    def at(self,x,z,raise_by=0,section=None):
        width, front, back, power = section or self.section(z)
        u = min(1.0,abs(x)/max(width,.000001))
        edge = max(0,1-u**power)**(1/power)
        y = (back-front)*.5 - (front+back)*.5*edge
        y -= self.relief(x,z)*ease(edge*1.43)
        return Vector((x,y-raise_by,self.z+z))

    def ring(self,a,z,offset=0):
        section = self.section(z)
        width, front, back, power = section
        x = sin(a)*width
        if cos(a) >= 0:
            p = self.at(x, z, 0, section)
        else:
            p = Vector((x,(back-front)*.5 - (back+front)*.5*cos(a),self.z+z))
        return p + Vector((sin(a),-cos(a),0))*offset

    def tissue(self,p):
        x,y,z = p.x,p.y,p.z-self.z
        a = abs(x)
        c = self.skin*(.993+.034*noise.noise(p*15)+.023*noise.noise(p*52))
        if y>-.105:
            return c*.92
        e, w, h, tilt, _ = self.eye
        nz,_,wing,_,skew = self.nose
        mz,mw = self.mouth[:2]
        # Gradasi panas pipi, rongga mata, bayangan bibir dan batang hidung.
        c = c.lerp(self.lip,.22*g(a,.252,.133)*g(z,-.151,.091)+.23*g(x,skew,wing*1.12)*g(z,-nz,.060))
        c *= 1-.26*g(a,e,.128)*g(z,.010,.081) - .13*g(a,0,.097)*g(z,-nz-.038,.021)
        c *= 1-.13*g(a,0,.11)*g(z,-mz-.064,.018)-.17*g(a,mw,.025)*g(z,-mz+self.mouth[4],.022)
        c *= 1-.42*g(abs(x-skew),wing*.53,wing*.199)*g(z,-nz*1.088,.010)
        c *= 1-.12*g(a,wing+.011,.012)*g(z,-nz,.029)
        if self.who in ("pirate","knight","farmer"):
            u = ease((-z-.193 - .151*g(a,.036,.176))/.143)
            c = c.lerp(self.hair,.28*u*(.95+.37*noise.noise(p*89)))
        if self.age:
            wrinkle = g(z,-.067-.018*self.age+1.24*(a-e)**2,.007)*g(a,e,.094)
            for level in (.209,.249,.283):
                wrinkle += g(z,level+.009*cos(x*21+level*39)+.018*g(a,0,.041),.006)*g(a,.11,.156)
            for k in (-1,0,1):
                wrinkle += g(z,tilt+k*.016+(a-e-w)*(.35*k-.14),.006)*g(a,e+w+.043,.039)
            c *= 1 - .212*sat(wrinkle)*self.age
        return c

    def skull(self):
        low, high = self.span
        # Banyak titik di hidung dan bibir. Bagian belakang kepala lebih renggang.
        levels = [-low*cos(pi*.5*i/69) for i in range(69)]
        levels += [high*sin(pi*.5*i/55) for i in range(56)]
        angles = [(i/54)*.85 + (i/54)**3*(pi/2-.85) for i in range(-54,54)]
        angles += [pi/2+pi*i/34 for i in range(34)]
        mesh = grid(len(levels),len(angles),lambda u,v: self.ring(angles[round(v*len(angles))],levels[round(u*(len(levels)-1))]),True)
        put("head",paint(mesh,self.tissue,SKIN,.10,self.ember,.025))
        for side in (-1,1):
            self.ear(side)
            nz, _, wing, _, skew = self.nose
            x = side*wing*.52+skew*.76
            path = [self.at(x+side*wing*t,-nz*1.081+.003*(i-1)**2,.003) for i,t in enumerate((-.182,0,.188))]
            put("head",paint(tube(path,[.002,.007,.002],7,n=4),self.lip*.29,SKIN,.0))
        if self.who=="farmer":
            for _ in range(61):
                x = random.choice((-1,1))*random.uniform(.082,.344)
                z = random.gauss(-.15,.033)
                k = random.uniform(.0025,.0064)
                put("head",paint(ell(self.at(x,z,.0005),(k,k*.69,k),2),self.skin*random.uniform(.48,.74),SKIN,.07))
        # Leher melebar pada pertemuan dengan otot bahu.
        radius = .187 if self.female else (.236 if self.who in ("pirate","knight") else .212)
        for_neck = [(radius*1.79,1.62),(radius*1.38,1.76),(radius,1.985),(radius,2.19),(radius*1.18,2.42)]
        neck = lathe(for_neck,48,at=(0,.081,0),depth=.98)
        # Otot leher mengikuti kulit, menipis ke arah tulang selangka.
        for v in neck.data.vertices:
            p=v.co
            t=ease((p.z-1.81)/.51)
            front=ease((.104-p.y)/.098)
            ridge=g(abs(p.x),radius*(.30+.69*t),radius*.25)*sin(pi*t)
            throat=g(p.x,0,.055)*g(p.z,2.023,.070)
            p.y-=front*(.017*ridge+(.008 if self.female else .015)*throat)
        put("head",paint(neck,lambda p:self.skin*(1-.38*ease((p.z-1.91)/.36)),SKIN,.08,self.ember))

    def ear(self,s):
        w = self.jaw[3]
        elf = self.who=="goblin"
        # Lekukan daun telinga.
        edge = [(0,.084),(.055,.137),(.123,.118),(.136,.043),(.107,-.033),(.069,-.148),(.013,-.163),(-.023,-.093),(-.023,.001),(0,.084)]
        if elf:
            edge = [(0,.104),(.141,.148),(.367,.210),(.595,.291),(.436,.071),(.202,-.081),(.065,-.160),(-.015,-.117),(-.025,.028),(0,.104)]
        def pt(x,z,d=0):
            return Vector((s*(w-.037+x),-.021+.22*x+.21*z-d,self.z-.045+z))
        center = pt(.109 if elf else .038,-.022,-.011)
        loop = smooth_path([pt(x,z) for x,z in edge],4)
        def bowl(u,v):
            p = center.lerp(loop[round(v*(len(loop)-1))],u)
            p.y -= .029*u*u
            return p
        shell=grid(8,len(loop)-1,bowl,True,.039)
        put("head",paint(shell,lambda p:mix(self.lip,self.skin,(p-center).length*5+.32),SKIN,.08,self.ember))
        put("head",paint(tube([pt(x,z,.025) for x,z in edge],[.021,.022,.017,.004 if elf else .016,.016,.021,.034,.025,.022,.021],9,n=4),self.skin,SKIN,.08,self.ember))
        for curve in [[(.014,-.111),(.082,-.013),(.274,.117) if elf else (.075,.079)],[(.061,-.014),(.023,.018),(.004,.046)]]:
            put("head",paint(tube([pt(x,z,.025) for x,z in curve],[.009,.015,.005],8),self.skin*.95,SKIN,.07,self.ember))

    def eye_limits(self, t):
        _,_,height,tilt,_ = self.eye
        k = max(0,1-t*t)
        center = tilt*t + .002
        return center - .432*height*k**.82*(1+.16*t), center + .568*height*k**.68*(1-.17*t)

    def ocular(self, s):
        tag = "L" if s<0 else "R"
        group = "lid"+tag
        e,w,h,tilt,ir = self.eye
        blink_axis = self.at(s*e,0,-.063)
        groups_origin[group] = blink_axis
        ink = self.hair*.42 if self.who not in ("witch","granny") else rgb("482A33")
        upper = self.skin.lerp(self.lip,.40)*.87
        def surface(x,z,offset=0):
            t = (x-e)/w
            # Kornea berada di depan kelopak, kedua sudut menempel pada kulit.
            local = max(0.,1-t*t)
            dome = (.021 + self.orbit*.64)*local**1.42 - .019*((z-tilt*t)/h)**2
            return self.at(s*x,z,.007+max(0,dome)+offset)
        def white(u,v):
            t = 2*v-1
            lo,hi = self.eye_limits(t)
            return surface(e+w*t,lo+(hi-lo)*u)
        def sclera(p):
            t = (s*p.x-e)/w
            lo,hi = self.eye_limits(t)
            u = sat((p.z-self.z-lo)/max(.001,hi-lo))
            return mix(rgb("FFF4E5"),self.lip,.06+.55*abs(t)**3)*(.97-.36*u**3)
        put(group,paint(grid(10,31,white),sclera,PAINT,.06,self.ember,.0))
        ix, iz = e-.005, h*.025
        def disk(u,v):
            a=(2*v-1)*pi/2
            x = ix + ir*sin(a)
            lo,hi = self.eye_limits((x-e)/w)
            b,t = max(lo,iz-ir*cos(a)),min(hi,iz+ir*cos(a))
            return surface(x,b+(t-b)*u,.003)
        def fibres(p):
            x,z = (s*p.x-ix)/ir,(p.z-self.z-iz)/ir
            phi = atan2(z,x)
            d = math.hypot(x,z)
            col = self.iris*(1.05-.55*z+.11*cos(27*phi+5*d)+.12*sin(17*phi-9*d))
            col = mix(col,rgb("D9A35D"),.33*g(d,.51,.13))
            return mix(col,rgb("170F1E"),.86*ease((d-.78)/.153))
        put(group,paint(grid(17,25,disk),fibres,PAINT,.105,self.ember,.0))
        def circle(cx,cz,r,color,dep,glow):
            def patch(u,v):
                x,z = cx+r*u*cos(tau*v),cz+r*u*sin(tau*v)
                lo,hi = self.eye_limits((x-e)/w)
                return surface(x,max(lo,min(hi,z)),dep)
            put(group,paint(grid(4,18,patch,True),color,PAINT,.02,glow,0))
        circle(ix,iz,ir*(.61 if self.who=="ghost" else .48),rgb("0F0A15"),.0048,self.ember)
        circle(ix-s*ir*.32,iz+ir*.29,ir*.155,rgb("FFFCF0"),.0065,.93)
        circle(ix+s*ir*.39,iz-ir*.36,ir*.074,rgb("C7EEFA"),.006,.65)
        for up in (0,1):
            first=len(groups[group])
            sign = 1 if up else -1
            def fold(u,v):
                t = v*2-1
                ab = max(0.,1-t*t)**.58
                x,z = e+w*t,self.eye_limits(t)[up]
                a = surface(x,z,.001)
                b = self.at(s*x,z+sign*ab*(.060 if up else .044),-.002)
                c = a.lerp(b,u)
                c.y -= .008*sin(pi*u)*ab
                return c
            put(group,paint(grid(7,29,fold),upper if up else self.skin*.98,SKIN,.07,self.ember,.08))
            line = [white(up,i/20)+Vector((0,-.004,0)) for i in range(21)]
            thick = (.0076 if self.female else .0056) if up else .0027
            rr = [max(.0017,thick*sin(i*pi/20)**.52*(.77+.47*i/20)) for i in range(21)]
            put(group,paint(tube(line,rr,7,n=2),ink if up else self.lip*.76,PAINT,.025,self.ember))
            if up:
                path = [fold(.87,i/16) for i in range(1,16)]
                put(group,paint(tube(path,[.001]+[.0035]*13+[.001],6,n=2),self.lip*.71,SKIN,.05,self.ember))
                if self.female:
                    for i in range(9):
                        a = white(1,.61+.04*i)
                        put(group,paint(tube([a,a+Vector((.009*s,-.012,.004)),a+Vector((s*(.011+.002*i),-.017,.015))],[.0036,.0025,.001],5,n=3),ink,HAIR,.03))
            # Penanda sementara untuk membedakan kulit dan bola mata setelah join.
            for obj in groups[group][first:]:
                attr=obj.data.attributes.new("Kelopak","INT","POINT")
                for v in attr.data:
                    v.value=sign
        # Alis mengikuti tonjolan pelipis. Ada selisih ketinggian alami kanan dan kiri.
        level,breadth,peak = self.brow
        level += s*(.013 if self.who in ("witch","pirate","goblin") else .004)
        groups_origin["brow"+tag] = self.at(s*e,level,.023)
        def ridge(t):
            x = e+1.265*w*(2*t-1)
            z = level + peak*sin(pi*t**1.37) + .50*tilt*(2*t-1) - .013*t
            return x,z,breadth*(.67+.37*sin(t*pi*1.5))*(1-.96*t**5)
        def brow(u,v):
            x,z,r = ridge(v)
            return self.at(s*x,z+(2*u-1)*r,.010+r*.37*sin(u*pi))
        col = self.hair*.79 if self.who!="granny" else self.hair*.63
        put("brow"+tag,paint(grid(8,29,brow,thick=.008),col,HAIR,.06,self.ember,.25))
        for j in range(22):
            t = j/23
            base = brow(.10,t)
            put("brow"+tag,paint(tube([base,brow(.61,t+.034)+Vector((0,-.003,0)),brow(1,min(.999,t+.042+.07*t))],[.001,.0028,.001],5,n=2),col*(.79+random.random()*.61),HAIR,.09,self.ember))

    def blink(self,obj):
        # Kelopak atas menyapu kornea, kelopak bawah naik sedikit. Iris dan
        # pantulan tetap bulat dan tertutup kulit ketika mata terpejam.
        obj.shape_key_add(name="Basis")
        key = obj.shape_key_add(name="Kedip")
        layers=obj.data.attributes["Kelopak"]
        e,w,h,_,_ = self.eye
        for i,v in enumerate(key.data):
            side=layers.data[i].value
            if side==0:
                continue
            x,y,z=v.co
            t=max(-1.,min(1.,(abs(x)-e)/w))
            lo,hi=self.eye_limits(t)
            ab=max(0,1-t*t)**.58
            rim=hi if side>0 else lo
            width=(.060 if side>0 else .044)*ab
            z-=self.z
            u=sat((z-rim)*side/max(.001,width))
            close=lo+.21*(hi-lo)-.001*side
            z+=(close-rim)*(1-u)
            depth=(.019+(.029+self.orbit*.69)*ab**2.2+.019*sin(pi*u))*(1-u*u)
            if u<.10:
                depth+=.006
            v.co=self.at(x,z,depth)
        obj.data.attributes.remove(layers)

    def expression(self,mood):
        group = "mouth_"+mood
        mz,w,hu,hl,lift,slant = self.mouth
        happy = mood=="happy"
        angry = mood=="angry"
        w *= 1.107 if happy else (.955 if angry else 1)
        lift = .051 if happy else (-.034 if angry else lift)
        gap = .072 if happy else (.025 if angry else .004)
        def aperture(t):
            k = max(.0,1-t*t)
            z = -mz + lift*t*t + slant*t + .005*cos(2*pi*t)*k
            return z+gap*.21*k,z-gap*.79*k**.82
        def band(upper,u,v):
            t = v*2-1
            x = t*w
            k = max(.0,1-t*t)**.62
            top,bot = aperture(t)
            if upper:
                h = hu*(1-.31*g(t,0,.14)+.17*g(abs(t),.27,.16))
                z = top + h*u*k
            else:
                z = bot - hl*u*k
            d = (.012*(1-u)+.0015 + (.012 if upper else .017)*sin(pi*u)**.8)*k
            return self.at(x,z,d+.003)
        for upper in (True,False):
            col = self.lip*(.80 if upper else 1.04)
            put(group,paint(grid(8,35,lambda u,v:band(upper,u,v)),lambda p: col*(1-.31*(p.x/w)**4),SKIN,.105 if upper else .17,self.ember,.02))
        def inside(u,v,part):
            k = (1,.838,.60)[part]
            t = (2*v-1)*k
            top,bot = aperture(t)
            f = max(0.,1-(t/k)**2)**.48
            if part==1:
                bot = top-gap*(.37 if happy else .74)*f
            elif part==2:
                top = bot+gap*.275*f
            return self.at(t*w,bot+(top-bot)*u,(.007 if not part else .010)*(1-t*t)+.0035)
        for part,col in enumerate(("360E1D","EFE0CA","BD5160")):
            if part==2 and not happy or part==1 and not (happy or angry):
                continue
            put(group,paint(grid(7,37,lambda u,v:inside(u,v,part)),rgb(col),PAINT,.035,self.ember))
        if self.who=="goblin":
            for side in (-1,1):
                a = band(False,.24,.5+side*.344)
                put(group,paint(tube([a,a+Vector((side*.008,-.013,.039)),a+Vector((side*.016,-.006,.074))],[.020,.014,.001],11),rgb("F5D6A1"),PAINT,.14))


def portrait(who):
    model = Portrait(who)
    model.skull()
    for s in (-1,1):
        model.ocular(s)
    for mood in ("idle","happy","angry"):
        model.expression(mood)
    return model
