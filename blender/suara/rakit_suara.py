"""Rakit efek suara Potion Panic dari berkas CC0. Pakai: python -I rakit.py <folder_unduh> <folder_keluar>"""
import sys, os, subprocess, numpy as np, concurrent.futures as cf
R=44100; U,OUT=sys.argv[1:3]
UI,RPG=U+"/z_ui/isi/Audio/",U+"/z_rpg/isi/OGG/"
C,W,J,L=U+"/z_100/isi/",U+"/z_water/isi/",U+"/z_jingle/isi/OGG/jingles_",U+"/lepas/"
def load(f,af="anull"):
    d=subprocess.run(["ffmpeg","-v","error","-i",f,"-af",af,"-ac","1","-ar",str(R),"-f","f32le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(d,np.float32).copy()
def s(f,gain=1.0,at=0.0,cut=None,start=0.0,rate=1.0,af="anull",fade=.05,fin=0.0):
    """satu lapisan: buang hening awal, potong, ubah tinggi nada, letakkan di detik 'at'"""
    x=load(f,af); x=x/np.abs(x).max(); on=np.argmax(np.abs(x)>.04); x=x[max(0,on-60)+int(start*R):]
    if rate!=1: x=np.interp(np.arange(0,len(x)-1,rate),np.arange(len(x)),x)
    if cut: x=x[:int(cut*R)]
    x=x.astype(np.float64); n=min(len(x),int(fade*R)); x[-n:]*=np.linspace(1,0,n)
    if fin: n=int(fin*R); x[:n]*=np.linspace(0,1,n)
    return np.concatenate([np.zeros(int(at*R)),x*gain])
def mix(*a):
    o=np.zeros(max(map(len,a)))
    for x in a: o[:len(x)]+=x
    return o
def loop(f,fade=.4,af="anull"):
    """ujung disilangkan ke awal supaya sambungannya mulus"""
    x=load(f,af).astype(np.float64); n=int(fade*R); t=np.linspace(0,1,n); y=x[:-n].copy(); y[:n]=y[:n]*np.sqrt(t)+x[-n:]*np.sqrt(1-t); return y
def chime(rates,step,dur,at=0.0,gain=1.0):
    """rangkaian nada lonceng; rate 1.0 = nada asli, 2.0 = satu oktaf di atasnya"""
    return mix(*[s(C+"bell_01.ogg",gain,at+i*step,cut=dur,rate=r,fade=dur*.6) for i,r in enumerate(rates)])
# nama: (gelombang, keras aktif dalam dB)
S={
"tap":lambda:(mix(s(C+"glass_01.ogg",.7,cut=.14,rate=1.25),s(C+"wooden_03.ogg",.5,cut=.1)),-23),
"back":lambda:(mix(s(C+"wooden_02.ogg",.8,cut=.18,rate=.85),s(C+"glass_01.ogg",.3,cut=.1,rate=.9)),-24),
"popup":lambda:(s(C+"wooden_02.ogg",cut=.12,rate=1.1,af="lowpass=4000",fade=.08),-28),
"deny":lambda:(mix(s(C+"wooden_01.ogg",cut=.14,rate=.7),s(C+"wooden_01.ogg",.8,.13,cut=.18,rate=.6)),-21),
"add":lambda:(mix(s(C+"plop_02.ogg"),s(W+"bubble_02.ogg",.7,.05)),-18),
"place":lambda:(s(C+"wooden_03.ogg"),-20),
"chop":lambda:(mix(s(RPG+"chop.ogg"),s(C+"wooden_01.ogg",.45)),-17),
"stir":lambda:(mix(s(W+"loop_water_01.ogg",.6,cut=1.0,fade=.4,fin=.08,af="lowpass=3500"),s(C+"wooden_02.ogg",.35,.02),s(W+"bubble_01.ogg",.6,.25),s(C+"wooden_02.ogg",.3,.5,rate=.92)),-19),
"heat":lambda:(mix(s(C+"switch_01.ogg",.6),s(L+"fire-1_0.ogg",1,.05,cut=.7,start=1.9,fade=.3)),-20),
"pour":lambda:(mix(s(W+"splash_04.ogg",.7,af="lowpass=5000"),s(W+"loop_water_01.ogg",.8,cut=.8,fade=.5,af="lowpass=4000")),-20),
"ready":lambda:(mix(chime([1.0,1.5],.12,.8),s(L+"magical_1_0.ogg",.45)),-18),
"warning":lambda:(mix(*[s(C+"bell_02.ogg",1,.19*i,cut=.18,rate=1.12) for i in range(4)]),-20),
"burned":lambda:(mix(s(L+"explosion.mp3",cut=1.9,fade=1.1),s(RPG+"metalPot1.ogg",.25,.1)),-15),
"wipe":lambda:(s(RPG+"cloth1.ogg"),-19),
"fan":lambda:(s(RPG+"cloth2.ogg",rate=1.15),-20),
"bin":lambda:(mix(s(C+"wooden_01.ogg"),s(C+"glass_03.ogg",.3,.05)),-18),
"bottle":lambda:(mix(s(W+"bubble_01.ogg",.7,cut=.32),s(W+"bubble_01.ogg",.6,.2,cut=.3,rate=1.2),s(L+"fs882264.ogg",1,.46),s(C+"glass_02.ogg",.35,.6)),-18),
"served":lambda:(mix(s(C+"glass_02.ogg",.5),s(RPG+"handleCoins.ogg",.9,.12),chime([1.0,1.26,1.5],.07,.6,at=.1,gain=.45)),-18),
"wrong":lambda:(mix(chime([.75,.53],.16,.9),s(C+"weird_02.ogg",.35,cut=.6,fade=.3,af="lowpass=3000")),-20),
"arrive":lambda:(s(L+"fs192761.ogg",af="lowpass=9000"),-22),
"angry":lambda:(mix(chime([.5,.47,.35],.17,.9),s(C+"door_close_01.ogg",.9,.75)),-18),
"sneeze":lambda:(mix(s(L+"sneeze.ogg",rate=.82),s(L+"explosion.mp3",.45,.5,cut=.9,fade=.7,af="highpass=250")),-17),
"frog":lambda:(mix(s(L+"croak_01_0.mp3",af="highpass=180,lowpass=5000,afftdn=nf=-40",cut=.45),s(L+"croak_01_0.mp3",.85,.42,cut=.5,rate=1.08,af="highpass=180,lowpass=5000,afftdn=nf=-40")),-18),
"smoke":lambda:(mix(s(C+"explosion.ogg",.7,af="lowpass=1500"),s(W+"loop_rain.ogg",.6,.03,cut=.9,fade=.7,fin=.05,af="lowpass=6000")),-20),
"swap":lambda:(s(L+"magical_3.ogg",fade=.3),-20),
"star":lambda:(mix(chime([1.5,2.0],.06,.7),s(L+"magical_7_0.ogg",.3,cut=.5,fade=.3,rate=1.3)),-19),
"buy":lambda:(mix(s(L+"fs878619.ogg"),s(RPG+"handleCoins.ogg",.35,.25)),-19),
"win":lambda:(mix(chime([1.0,1.26,1.5,2.0],.15,1.0),chime([1.0,1.5,2.0],0,1.3,at=.66,gain=.8),s(L+"magical_2.ogg",.45,.6)),-17),
"lose":lambda:(chime([1.0,.84,.67,.5],.34,1.2),-19),
"page":lambda:(s(RPG+"bookFlip2.ogg"),-22),
"door":lambda:(mix(s(C+"door_open.ogg",.8),s(L+"fs192761.ogg",.35,.25,af="lowpass=9000")),-20),
"tick":lambda:(s(C+"wooden_03.ogg",cut=.1,rate=1.5),-25),
"loop_bubble":lambda:(loop(W+"loop_bubbles_02.ogg"),-26),
"loop_fire":lambda:(loop(L+"fire-1_0.ogg"),-26),
}
def buat(id):
    x,db=S[id](); b=x[:len(x)//441*441].reshape(-1,441); r=np.sqrt((b**2).mean(1)); a=r[r>r.max()*.1]
    x*=10**(db/20)/np.sqrt((a**2).mean()); p=np.abs(x).max()
    if p>.9: x=np.tanh(x/.9*1.0)*.9 if p<2.2 else x*.9/p
    if not id.startswith("loop"): x[:44]*=np.linspace(0,1,44)
    f=f"{OUT}/{id}.ogg"
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(R),"-ac","1","-i","-","-c:a","libvorbis","-q:a","4","-map_metadata","-1",f],input=x.astype(np.float32).tobytes(),check=True)
    return id,len(x)/R,np.abs(x).max(),os.path.getsize(f)
def musik(a):
    id,f=a; o=f"{OUT}/mus_{id}.ogg"
    subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-af","loudnorm=I=-18:TP=-2:LRA=9","-ar",str(R),"-ac","2","-c:a","libvorbis","-q:a","3","-map_metadata","-1",o],check=True); return id,0,0,os.path.getsize(o)
os.makedirs(OUT,exist_ok=True)
with cf.ThreadPoolExecutor(3) as ex:
    r=list(ex.map(buat,S))+list(ex.map(musik,[("menu",U+"/musik/TownTheme.mp3"),("shop",U+"/musik/hot_spring_town.mp3"),("festival",U+"/musik/Loop_The_Old_Tower_Inn.wav")]))
for x in r: print("%-12s %.2f dtk puncak %.2f %6d B"%x)
print("total",sum(x[3] for x in r))
