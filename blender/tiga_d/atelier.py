"""Rambut, penutup kepala dan atribut khusus. Semua koordinat relatif ke garis mata."""
from pahat import *
from math import sin, cos, pi, tau, sqrt, atan2
from wajah import ease, sat

gold="E1AD58"
silver="CDDEEF"
front=Vector((0,-1,0))
up=Vector((0,0,1))


def detail(o,c,k=METAL,gloss=None,glow=0,group="head"):
    if gloss is None:
        gloss={METAL:.79,HAIR:.18,CLOTH:.06,GLASS:.75}.get(k,.15)
    return put(group,paint(o,rgb(c) if isinstance(c,str) else c,k,gloss,glow,.115))


def wire(path,c=gold,r=.012,kind=METAL,n=3,group="head"):
    return detail(tube(path,r,8,n=n),c,kind,group=group)


def stone(c,r,col,mount=gold):
    detail(ell(c,(r*.80,r*.44,r),3),mount)
    jewel=detail(ell(c+front*r*.29,(r*.64,r*.57,r*.84),2),col,GLASS,.84,.13)
    for p in jewel.data.polygons:
        p.use_smooth=False


def ribbon(points,widths,col,depth=.63,grooves=5,glow=.0):
    """Seikat rambut beralur dengan penampang pipih mengikuti arah sisir."""
    path=smooth_path(points,5)
    radii=smooth_path([Vector((w,0,0)) for w in widths],5)
    frames=[]
    for i,p in enumerate(path):
        t=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
        v=frames[-1][1] if frames else front
        if abs(v.dot(t))>.985:
            v=t.orthogonal()
        a=t.cross(v).normalized()
        frames.append((a,a.cross(t)))
    def strand(u,v):
        i=round(u*(len(path)-1))
        q=v*tau
        a,b=frames[i]
        return path[i]+(a*cos(q)+b*sin(q)*depth)*max(.001,radii[i].x)*(1+.047*cos(grooves*q+.8*u))
    def tone(p):
        return col*(.975+.19*noise.noise(Vector((p.x*52,p.y*60,p.z*10)))+.09*sin(p.x*69+p.y*91+p.z*7))
    detail(grid(len(path),grooves*3,strand,True),tone,HAIR,.19,glow)
    if max(widths)>.084:
        for v in (.17,.366):
            path_f=[strand(i/12,v+.025*sin(i*.36)) for i in range(1,12)]
            wire(path_f,col*1.34,[.0015]+[.003]*9+[.0015],HAIR,n=2)


def hair(f,side=.0,volume=.04):
    def cap(u,v):
        a=tau*v
        edge=.348-.044*cos(5*a+side)*g(cos(a),1,.22)-.61*ease((.81-cos(a))/.99)
        edge+=.014*cos(a*9)+.025*sin(a*3+side)
        z=edge+(f.span[1]-edge)*sin(u*pi/2)
        p=f.ring(a,z,(volume+.008*sin(27*a+6*u))*(1-u**4))
        p.z+=volume*u
        if u==0:
            p=f.ring(a,edge,-.012)
        return p
    detail(grid(23,86,cap,True),lambda p:f.hair*(.89+.14*sin(atan2(p.x,-p.y)*44+p.z*5)),HAIR)


def swept(f,length=.25,roll=.03,count=6):
    for s in (-1,1):
        for i in range(count):
            t=i/(count-1)
            a=s*(.94+.46*t)
            c=f.ring(a+.21*s,.045+.14*t,.061)
            path=[f.ring(a*.38,.572,.029)+up*.038,f.ring(a*.65,.361+.113*t,.080),
                  f.ring(a,.209+.08*t,.114),c,
                  c+Vector((-s*roll,-.073,-length*.67)),c+Vector((s*roll,.02,-length))]
            ribbon(path,[.012,.103,.090,.075,.059,.001],f.hair*(.86+.19*t))


def waves(f,length):
    for i in range(17):
        a=1.08+(tau-2.16)*i/16
        p=f.ring(a,.039,.064)
        path=[f.ring(a-.18,.517,.022),f.ring(a-.08,.311,.079),p]
        for j in range(1,5):
            t=j/4
            path.append(p+Vector((.106*sin(a)*t+.064*sin(j*2.6+i*.78),.036*sin(t*6+i)+.11*t,-length*t+.106*t*t*cos(i*1.9))))
        ribbon(path,[.030,.108,.118,.135,.116,.080,.0015],f.hair*(.91+.20*sin(i*2.72)),.77,4)


def hat(f,locks,witch=False):
    c=Vector((0,.045,f.z+(.406 if witch else .394)))
    # Padatkan pangkal rambut sesuai ruang di bawah topi. Ujung helai tetap bebas.
    for obj in locks:
        for vert in obj.data.vertices:
            p=vert.co-c
            if p.z<-.18:
                continue
            limit=.427-.39*max(0,p.z) if witch else .429-.28*max(0,p.z)
            r=math.hypot(p.x,p.y/1.06)
            if r>limit:
                fit=1-ease((p.z+.18)/.153)*(1-limit/r)
                vert.co.x=p.x*fit
                vert.co.y=c.y+p.y*fit
    def edge(u,v):
        a=tau*v
        r=.44+(.525 if witch else .474)*u
        h=-.046*u+.069*sin(2*a-.48)*u*u+.147*cos(a)*u**1.2
        h+=.09*sin(3*a+.15)*u**2 if witch else .032*cos(5*a)*u**2
        return c+Vector((sin(a)*r,-cos(a)*(r+.043),h))
    def weave(p):
        phi=atan2(p.x,-p.y+.045)
        t=math.hypot(p.x,p.y-.045)
        return rgb("D69C4F")*(1+.067*cos(t*140)+.044*sin(phi*44+t*51))
    detail(grid(23,112,edge,True,.027), "291B3F" if witch else weave,CLOTH if witch else WOOD)
    for u in ([.94,.998] if witch else [.53,.75,.971,1]):
        wire([edge(u,k/80)+up*.012 for k in range(81)],gold if witch else "AC7337",
             .009 if u<.99 else .017,METAL if witch else WOOD,n=1)
    if witch:
        cone=[c+Vector(p) for p in ((0,0,-.01),(-.022,.016,.235),(-.071,.028,.456),(.032,.065,.630),(.238,.089,.754),(.391,.1,.688),(.48,.07,.529))]
        crown=tube(cone,[.492,.398,.265,.175,.107,.060,.002],42,n=6)
        # Buka dasar kerucut agar penutup bawaan tube tidak membelah rambut.
        bm=bmesh.new()
        bm.from_mesh(crown.data)
        bm.verts.remove(min(bm.verts,key=lambda v:v.co.z))
        bm.to_mesh(crown.data)
        bm.free()
        detail(crown,"422459",CLOTH)
        end=cone[-1]
        wire([end,end+Vector((.01,-.01,-.114))],gold,.006)
        stone(end+Vector((.01,-.012,-.147)),.053,"3AB398")
    else:
        crown=lathe([(.479,-.026),(.482,.075),(.439,.250),(.335,.369),(.17,.358),(0,.349)],76,c,depth=1.06)
        detail(crown,weave,WOOD)
        for k in range(4):
            detail(torus(c+up*(.168+k*.032),.461-.012*k,.006,depth=1.06,seg=46),"B67E3F",WOOD)
    def sash(u,v):
        a=tau*v
        h=.042+.137*u+.037*cos(a-.40)
        r=(.517-.337*h if witch else .500-.24*max(0,h-.079))+.005*cos(3*pi*u)
        return c+Vector((r*sin(a),-r*(1.023 if witch else 1.06)*cos(a),h))
    detail(grid(12,68,sash,True,.017),"75426B" if witch else "4E4525",CLOTH)
    if witch:
        stone(c+Vector((-.144,-.467,.193)),.090,"21988F")
        for k in range(9):
            a=k*.22-.24
            pos=sash(.76-.54*sin(k*pi/4)**2,a/tau)+Vector((sin(a),-cos(a),0))*.022
            detail(ell(pos,.012,2),gold)
    else:
        p=c+Vector((.351,-.385,.126))
        for k in range(3):
            angle=.18+k*.37
            axis=Vector((sin(angle),.07,cos(angle)))
            wire([p,p+axis*.23,p+axis*.362],"FCE2A3",[.012,.008,.003],WOOD)
            for j in range(7):
                detail(ell(p+axis*(.178+.023*j)+Vector((.018*(-1)**j,-.008,0)),(.018,.017,.047),2,RY(angle+(-1)**j*.45)),"F5C665",WOOD)


def farmer(f):
    start=len(groups["head"])
    hair(f)
    for s in (-1,1):
        for i in range(5):
            a=s*(1.155+.245*i)
            ribbon([f.ring(a,.316,.045),f.ring(a,.165,.064),f.ring(a-.05*s,.05,.038),f.ring(a-.1*s,-.127-.033*i,.033)],[.015,.079,.058,.002],f.hair*(1+.065*i))
    for k in range(8):
        a=(k-3.5)*.219
        ribbon([f.ring(a-.23,.51,.05),f.ring(a-.08,.412,.085),f.ring(a,.337+.022*cos(k),.062),
                f.ring(a+.20,.298-.051*sin(k*.92),.048)],[.013,.081,.072,.002],f.hair*(.91+.055*k))
    hat(f,groups["head"][start:])
    # Kumis tumbuh mengikuti lekuk filtrum. Ujung luar naik mengikuti pipi.
    for s in (-1,1):
        for k in range(4):
            ribbon([f.at(s*.006,-.283-.009*k,.005),f.at(s*.046,-.279-.010*k,.015),
                    f.at(s*.101,-.290-.008*k,.018),f.at(s*.148,-.304-.005*k,.015),
                    f.at(s*(.180+k*.004),-.284-.009*k,.007)],
                   [.006,.013,.012,.009,.001],f.hair*(.78+.13*k),.72,3)


def knight(f):
    # Helm terbuka dari pelat baja tempa dengan pelindung tulang pipi.
    def dome(u,v):
        a=v*tau
        t=u*pi/2
        z=.264+.47*sin(t)-.47*ease((.60-cos(a))/.86)*(1-u)**2
        r=cos(t)*(.537+.018*cos(t*4))
        return Vector((r*sin(a),.043-r*1.081*cos(a),f.z+z-.065*g(cos(a),1,.051)*(1-u)**3))
    detail(grid(22,84,dome,True,.036),"647C9B")
    for u,r,col in [(0,.025,gold),(.079,.014,silver)]:
        wire([dome(u,i/72) for i in range(73)],col,r,n=2)
    for s in (-1,1):
        for a in (.18,.78,1.48,2.36):
            wire([dome(.063+.926*j/12,s*a/tau)+Vector((.008*sin(s*a),-.008*cos(a),.009)) for j in range(13)],silver,.012,n=2)
        plate=[(.011,.228),(.105,.16),(.152,-.162),(.025,-.464),(-.051,-.367),(-.067,-.116),(-.047,.093)]
        pos=Vector((s*.439,-.211,f.z+.006))
        rot=RZ(s*.847)
        detail(prism(pos,[(s*x,z) for x,z in plate],.066,rot,.021),"7793AB")
        wire([pos+rot@Vector((s*x,-.036,z)) for x,z in plate[3:]],gold,.014,n=1)
        stone(pos+rot@Vector((0,-.053,.095)),.058,"652529")
        for j in range(4):
            a=s*(.47+j*.242)
            detail(ell(dome(.045,a/tau)+Vector((.019*sin(a),-.019*cos(a),0)),.019,2),gold)
    wire([dome(0,0),dome(.40,0),dome(.79,0),dome(1,0),dome(.50,.5)],gold,[.032,.042,.04,.035,.018])
    stone(dome(.187,0)+front*.035,.082,"A2262F")
    root=Vector((0,-.069,f.z+.713))
    for j in range(11):
        t=(j-5)/5
        ribbon([root+Vector((t*.042,0,0)),root+Vector((t*.103,.011,.215-.065*t*t)),
                root+Vector((t*.143,.291,.286-.113*t*t)),root+Vector((t*.153,.639,.084-.173*t*t)),
                root+Vector((t*.154,.798,-.35+.109*sin(j)))],[.026,.060,.063,.063,.002],rgb("B21C31")*(1+.25*cos(j*1.6)),.65,4)
    detail(lathe([(.099,-.02),(.095,.057),(.112,.09)],30,root),gold)


def earrings(f,colors):
    for s in (-1,1):
        c=Vector((s*(f.jaw[3]+.022),-.085,f.z-.182))
        detail(torus(c-up*.043,.046,.010,RX(pi/2),seg=22),gold)
        stone(c-up*.131,.046,colors)


def witch(f):
    start=len(groups["head"])
    hair(f,.27)
    waves(f,.93)
    swept(f,.67,.073,3)
    hat(f,groups["head"][start:],True)
    earrings(f,"48D5C0")
    detail(ell(f.at(-.21,-.287,.003),.013,3),"60352C",SKIN)


def granny(f):
    hair(f,-.51,.054)
    bun=Vector((0,.28,f.z+.58))
    detail(ell(bun,(.328,.309,.28),4),f.hair,HAIR)
    for i in range(8):
        a=tau*i/8
        ribbon([bun+Vector((.23*sin(a),-.11,.14*cos(a))),bun+Vector((.293*sin(a),0,.254*cos(a))),
                bun+Vector((.28*sin(a+.74),.191,.186*cos(a+.74))),bun+Vector((.097*sin(a+1),.24,.06*cos(a+1)))],
               [.019,.084,.071,.002],f.hair*(.79+.22*(i%3)),.61,4)
    for s in (-1,1):
        for i in range(6):
            ribbon([f.ring(.05*s,.327+.039*i,.058),f.ring(.55*s,.316+.046*i,.105),f.ring(1.05*s,.223+.05*i,.077),
                    f.ring(1.59*s,.112+.045*i,.093),f.ring(2.3*s,-.043+.056*i,.074)],
                   [.014,.083,.074,.083,.002],f.hair*(.88+.065*(i%4)))
        ribbon([f.ring(1.12*s,.231,.065),f.ring(1.18*s,.088,.068),f.ring(1.21*s,-.047,.058),f.ring(1.21*s,-.151,.018)],[.043,.051,.033,.001],f.hair)
        c=Vector((s*.187,-.519,f.z-.035))
        detail(torus(c,.138,.011,RZ(s*.116)@RX(pi/2),.941,44),"985721")
        wire([c+Vector((s*.134,.018,.016)),Vector((s*.39,-.461,f.z+.001)),Vector((s*.46,.034,f.z+.038))],"AC713B",.011)
        detail(ell(c+Vector((s*.141,.011,.018)),.021,2),gold)
        detail(ell((s*.44,-.076,f.z-.194),.045,3),"FFF3D8",GLASS,.48)
    wire([Vector((x,-.531,f.z+.001+.023*cos(x*23))) for x in (-.055,-.027,0,.027,.055)],"B47944",.012)

def goblin(f):
    # Anting pada daun telinga dan jambul diikat di atas kulit kepala.
    for s in (-1,1):
        for k in range(1+(s==1)):
            c=Vector((s*(.599+.059*k),.008,f.z-.174+.037*k))
            detail(torus(c,.077-.016*k,.012,RX(pi/2),seg=24),gold)
        path=[f.at(s*.22,-.18),f.at(s*.29,-.16,.002),f.at(s*.347,-.102,.002)]
        wire(path,"65522B",[.002,.006,.001],SKIN)
    base=Vector((-.046,.09,f.z+.578))
    def comb(u,v):
        a=tau*v
        edge=.247+.05*cos(a-.40)
        z=edge+(f.span[1]-edge)*sin(u*pi/2)
        p=f.ring(a,z,(.023+.006*cos(a*24))*(1-u**3))
        p.z+=.031*u
        return p
    detail(grid(15,72,comb,True),f.hair*.79,HAIR)
    for k in range(12):
        a=k*tau/12
        t=Vector((sin(a),-cos(a),0))
        ribbon([f.ring(a,.261+.05*cos(a-.40),-.010),f.ring(a,.416,.039),base+t*.102,base+up*.127+t*.061],
               [.027,.108,.076,.022],f.hair*(.90+.34*sin(4*a)),.51,4)
        ribbon([base+up*.102+t*.059,base+Vector((-.038,.056,.233))+t*.121,
                base+Vector((-.126,.202,.295))+t*.143,base+Vector((-.188,.387,.226))+t*.159,
                base+Vector((-.291,.509,.028))+t*.140],[.033,.084,.090,.066,.001],
               f.hair*(.92+.26*sin(3*a)),.72,4)
    for k in range(3):
        detail(torus(base+up*(.061+k*.036),.116-k*.009,.024,seg=31),gold if k!=1 else "A12F23")
    for i in range(2):
        path=[f.ring(a*tau/54,.242+.022*i+.05*cos(a*tau/54-.4),.036) for a in range(55)]
        wire(path,"96432A" if not i else "B15530",.034,CLOTH,n=2)
    stone(f.at(-.06,.303,.078),.074,"24A690")
    for idx,(x,z) in enumerate([(-.24,-.21),(-.277,-.219),(.319,-.157)]):
        detail(ell(f.at(x,z),.014+idx*.003,2),f.skin*.85,SKIN)


def pirate(f):
    hair(f)
    waves(f,.70)
    for s in (-1,1):
        for k in range(9):
            t=k/8
            x=s*(.019+.373*t)
            z=-.476+.28*t**2
            a=f.at(x,z,.003)
            l=.318-.127*t+.038*cos(k*2.26)
            ribbon([a,a+Vector((.03*s,-.042,-l*.27)),a+Vector((-.035*s,-.094,-l*.76)),
                    a+Vector((-.079*s,-.088,-l))],[.026,.068,.045,.002],f.hair*(1.02+.39*sin(k*3.65)),.76,4)
        for k in range(5):
            ribbon([f.at(s*.016,-.297,.020),f.at(s*.080,-.309-.005*k,.032),
                    f.at(s*.150,-.317-.009*k,.048),f.at(s*.222,-.36-.018*k,.054),
                    f.at(s*.237,-.446-.018*k,.034)],[.008,.033,.035,.023,.001],f.hair*(1.36-.10*k),.80,4)
        for k in range(3):
            p=f.ring(s*(1.12+k*.052),.081,.025)
            ribbon([p,p+Vector((0,-.032,-.187)),f.at(s*.358,-.306,.035),f.at(s*.280,-.478,.081)],
                   [.036,.059,.063,.007],f.hair*(.92+.22*k),.73,4)
    # Tambalan kulit di mata kanan dan bekas luka melintang di sisi kiri.
    eye=Vector((.193,-.492,f.z+.006))
    for xx in [[(.255,.073),(.35,.141),(.43,.163)],[(.094,.06),(-.069,.144),(-.281,.248),(-.417,.206)]]:
        wire([f.at(x,z,.03) for x,z in xx],"39232A",.021,PAINT)
    detail(ell(eye,(.149,.043,.127),4,RZ(.19)),"311F23",PAINT)
    wire([eye+RZ(.19)@Vector((.132*cos(tau*i/32),-.024,.112*sin(tau*i/32))) for i in range(33)],"89553A",.006,PAINT,1)
    for i in (-1,1):
        detail(ell(eye+Vector((i*.107,-.032,.012)),.012,2),gold)
    wire([f.at(x,z,.002) for x,z in [(-.305,.014),(-.289,-.065),(-.256,-.148),(-.197,-.248)]],
         "873F35",[.003,.011,.008,.001],SKIN,n=6)
    band=grid(12,64,lambda u,v:f.ring(tau*v,.186+.216*u+.034*cos(tau*v-.7),.037+.012*sin(u*10)),True,.026)
    detail(band,"872539",CLOTH)
    # Trikorn dengan pinggiran terangkat dan jahitan emas.
    c=Vector((0,.048,f.z+.381))
    detail(lathe([(.537,-.026),(.476,.227),(.356,.368),(.002,.396)],52,c),"251C29",CLOTH)
    def brim(u,v):
        a=tau*v
        k=.5+.5*cos(3*a-.32)
        r=.458+u*(.201+.244*k)
        return c+Vector((sin(a)*r,-cos(a)*r,.017+.393*(1-k)*u*u+.07*cos(a)+.061*sin(a)))
    detail(grid(17,89,brim,True,.041),"352531",CLOTH)
    for u in (.88,1):
        wire([brim(u,k/72)+up*.016 for k in range(73)],gold,.012 if u<1 else .018,n=2)
    base=brim(.89,.145)
    for i in range(3):
        ribbon([base,base+Vector((.054,-.07,.191)),base+Vector((.268+i*.027,-.025,.345-.085*i)),
               base+Vector((.522,.005,.402-.147*i))],[.012,.064,.079,.002],rgb(("A93235","CA8840","8A2838")[i]),.49)
    detail(torus((-.494,-.105,f.z-.242),.076,.013,RX(pi/2),seg=24),gold)


def princess(f):
    hair(f,.28,.066)
    waves(f,1.337)
    for s in (-1,1):
        for j in range(6):
            t=j/5
            path=[f.ring(.11,.345+.220*t,.067),f.ring(.51*s,.332+.216*t,.114),
                  f.ring(.945*s,.223+.23*t,.125),f.ring(1.49*s,.176+.183*t,.132),
                  f.ring(2.12*s,-.057+.231*t,.114)]
            ribbon(path,[.025,.062,.079,.098,.013],f.hair*(1+.19*j))
        for i in range(2):
            p=f.ring(s*(.991+i*.146),.199,.108)
            ribbon([p,p+Vector((s*.055,-.046,-.223)),p+Vector((s*.099,.078,-.48)),
                    p+Vector((s*.047,-.056,-.712)),p+Vector((s*.138,-.049,-.882)),
                    p+Vector((s*.066,-.101,-1.041))],[.033,.061,.079,.078,.051,.001],
                   f.hair*(1.44+.38*i),.61,5)
    earrings(f,"50C5E8")
    # Mahkota perak. Dua busur berjajar membentuk bulan sabit yang terbuka ke atas.
    def point(a,z,r=.557):
        return Vector((r*sin(a),-.006-r*cos(a),f.z+z))
    for i in range(2):
        wire([point(a,.251+.171*(1-cos(a*2))*.5+i*.061+.166*ease((abs(a)-1.19)/.36)) for a in [-pi+tau*j/80 for j in range(81)]],silver,.012+i*.005,n=2)
    stone(point(0,.279,.575),.081,"48CDEC",silver)
    for s in (-1,1):
        for i in range(4):
            a=(.265+.235*i)*s
            path=[point(a-.209*s,.331+.048*i),point(a-.093*s,.424+.036*i),
                  point(a,.591-.037*i,.526),point(a+.092*s,.450+.016*i),point(a+.19*s,.347+.037*i)]
            wire(path,silver,[.017,.012,.009,.012,.017])
            stone(point(a,.515-.028*i,.562),.039,"82B9F9" if i%2 else "F1FAFF",silver)
    c=point(0,.624,.537)
    arc=[c+Vector((.162*sin(a),0,-.183*cos(a))) for a in [-2.255+4.51*i/20 for i in range(21)]]
    wire(arc,"FDE4A8",[.003+.044*sin(pi*i/20)**1.5 for i in range(21)],n=2)
    stone(c+up*.071,.061,"64C8FF",silver)


def ghost(f):
    # Tudung arwah dan kain melayang dengan lipatan terpisah.
    pearl="B9E6F9"
    def silk(p):
        return mix(rgb("423977"),rgb(pearl),.1+p.z/2.71)
    def hood(u,v):
        a=tau*v
        base=Vector((.594*sin(a),-.481+.043*sin(a)**2,f.z+.767*cos(a)-.052))
        tip=Vector((.018,.817,f.z+.162))
        q=base.lerp(tip,u)
        q.x+=(.255+.019*sin(9*a))*sin(a)*sin(pi*u)
        q.z+=sin(pi*u)*(.336*cos(a)+.091)+.022*sin(a*6)*sin(pi*u)
        return q
    detail(grid(27,70,hood,True,.034),silk,CLOTH,.11,.28)
    for u in (.0,.064):
        wire([hood(u,j/70) for j in range(71)],silver if u==0 else "5885B9",.014,n=2)
    hair(f,volume=.026)
    for s in (-1,1):
        for j in range(4):
            a=s*(.87+.165*j)
            p=f.ring(a,.198,.048)
            ribbon([f.at(-.051+s*.034*j,.423+.032*j,.022),f.ring(a*.51,.301+.043*j,.057),
                    p,f.ring(a+.25*s,-.008,.052),f.ring(a+.27*s,-.196,.061),
                    f.ring(a+.22*s,-.312,.081)],[.016,.079,.072,.058,.045,.001],
                   rgb("6D95CD")*(.94+.043*j),.66,4,.19)
    def shroud(u,v):
        a=tau*v
        bend=(1-u)**2
        r=.32+.088*sin(pi*u)+.29*g(u,.803,.146)-.279*bend+.037*sin(9*a+u*4)*u
        return Vector((r*sin(a)+.52*bend,-.70*r*cos(a)+.10*sin(u*tau),.043+u*2.053+.144*sin(5*a-3*u)*sin(pi*u)))
    detail(grid(41,73,shroud,True,.017),silk,CLOTH,.125,.40,"body")
    def cowl(u,v):
        a=tau*v
        r=.296+u*(.52-.11*cos(a))+.034*sin(12*a)*u
        return Vector((r*sin(a),-r*.828*cos(a),2.165-.596*u+.091*cos(3*a)*u+.092*sin(7*a)*u**3))
    detail(grid(17,84,cowl,True,.035),lambda p:silk(p)*.85,CLOTH,.11,.29,"body")
    wire([cowl(1,i/84) for i in range(85)],silver,.014,n=2,group="body")
    for s,tag in [(-1,"L"),(1,"R")]:
        sh=Vector((s*.434,.006,1.736))
        el=sh+Vector((s*.32,-.133,-.442))
        wrist=el+Vector((-s*.298,-.362,.154))
        groups_origin["arm"+tag]=sh
        groups_origin["elbow"+tag]=el
        arm,fore="arm"+tag,"elbow"+tag
        detail(tube([sh,sh.lerp(el,.55),el],[.191,.143,.162],21),silk,CLOTH,.15,.29,arm)
        detail(tube([el,el.lerp(wrist,.44),wrist],[.162,.199,.103],22),silk,CLOTH,.15,.35,fore)
        palm=wrist+Vector((-.087*s,-.047,.068))
        detail(ell(palm,(.127,.071,.100),3,RY(s*.64)),pearl,SKIN,.094,.34,fore)
        for j in range(4):
            p=palm+Vector((-s*(.001+j*.039),.0,.064-j*.021))
            q=p+Vector((-s*(.122-.006*j),-.02,.152-.034*j))
            detail(tube([p,p.lerp(q,.59)+front*.021,q],[.031,.026,.012],8,n=4),pearl,SKIN,.08,.35,fore)
        detail(tube([palm,palm+Vector((.033*s,-.077,.086)),palm+Vector((-.024*s,-.088,.14))],[.046,.034,.021],9),pearl,SKIN,.09,.32,fore)
    orb=Vector((0,-.578,1.85))
    detail(ell(orb,.117,3),"9DFDF6",GLASS,.78,.68,"body")
    for i in range(2):
        detail(torus(orb,.175+i*.042,.009,RX(pi/2)@RY(i*.86+.24),.63,34),silver,METAL,.7,.19,"body")
    for s in (-1,1):
        for i in range(3):
            c=Vector((s*(.82+.171*sin(2*i)),.149,1.05+i*.469+s*.14))
            detail(tube([c,c+Vector((.103*s,0,.147)),c+Vector((-.024*s,.042,.332))],[.008,.068,.001],16),pearl,GLASS,.3,.66,"body")


def style(f):
    styles={"farmer":farmer,"witch":witch,"knight":knight,"princess":princess,
            "goblin":goblin,"pirate":pirate,"ghost":ghost,"granny":granny}
    styles[f.who](f)
