"""Свинота: огромная обычная свинья, разбирается на 8 кусков. Запуск из корня проекта."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
base={'__name__':'npcs'}; exec(open('tools/npcs.py').read(),base)
CODE='''
SKIN=(1,2,3); EARIN=(4,5,6); SNOUT=(192,118,114); DARK=(58,30,30); EYE=(38,22,18); LID=(188,128,118)
HOOF=(112,88,70); HOOF2=(84,66,54); HAIR=(236,214,190); FAT=(244,212,196); MEAT=(214,108,108); CUT=(176,62,70); BONE=(240,232,208)
# z, низ, верх, полуширина: профиль от крестца до пятака
PROFILE=[(-1.05,.76,.94,.04),(-1.00,.64,1.07,.23),(-.88,.54,1.18,.36),(-.68,.46,1.23,.42),(-.45,.42,1.22,.405),
 (-.15,.36,1.21,.43),(.15,.37,1.23,.44),(.40,.42,1.27,.43),(.60,.50,1.25,.365),(.76,.57,1.23,.30),(.90,.60,1.22,.265),
 (1.02,.61,1.17,.245),(1.14,.65,1.07,.18),(1.27,.68,.97,.12),(1.39,.68,.92,.105),(1.46,.675,.925,.12)]
K=spline(PROFILE,12)
def at(z):
    zz,lo,hi,rx=[np.interp(z,K[:,0],K[:,i]) for i in range(4)]
    return (lo+hi)/2,(hi-lo)/2,rx
def ring(z,k=1.0,n=44):
    y,ry,rx=at(z); t=(np.arange(n)+.5)/n*2*np.pi; c,s=np.cos(t),np.sin(t)
    return [np.array((k*rx*np.sign(a)*abs(a)**.88,y+k*ry*np.sign(b)*abs(b)**.92,z)) for a,b in zip(c,s)]
def side(z,y,s):
    """точка на боку туловища на заданной высоте"""
    yc,ry,rx=at(z); u=np.clip((y-yc)/ry,-.98,.98)
    return s*rx*(1-abs(u)**2.15)**.45
CUTS=(-1.05,-.42,.55,.86,1.46)
def endcut(p,z,way):
    for k,(f,col) in enumerate(((.965,FAT),(.80,MEAT),(.52,CUT),(.20,BONE),(.08,MEAT))):
        a=ring(z+way*(.003+k*.003),f); b=ring(z+way*(.006+k*.003),f)
        skin('cut_'+p,[a,b],col)
def leaf(p,pts,col,inner):
    """плоское заострённое ухо: (x,y,z, полуширина, толщина)"""
    P=spline(pts,8); V=[]; face=[]
    for i,q in enumerate(P):
        d=P[min(i+1,len(P)-1),:3]-P[max(i-1,0),:3]; d/=np.linalg.norm(d)
        n=np.array((q[0]*.8,.25,1.0)); n-=d*(n@d); n/=np.linalg.norm(n); u=np.cross(d,n)
        t=np.arange(28)/28*2*np.pi
        V.append([q[:3]+u*q[3]*np.cos(a)+n*(q[4]*np.sin(a)-.6*q[4]*(1-abs(np.cos(a)))*(np.sin(a)>0)) for a in t])
        face.append([q[:3]+u*q[3]*.66*np.cos(a)+n*(q[4]*.48+.004*np.sin(a)) for a in t])
    skin(p,V,col); skin(p,face[3:-6],inner)
def column(p,keys,col,n=30):
    """нога: горизонтальные кольца (y, x, z, полуширина, полуглубина)"""
    V=[]
    for y,x,z,rx,rz in spline(keys,8):
        V.append([np.array((x+rx*np.sin(t),y,z+rz*np.cos(t))) for t in np.arange(n)/n*2*np.pi])
    skin(p,V,col,True)

def legcut(p,y,x,z,rx,rz):
    """срез на верху ноги"""
    for k,(f,col) in enumerate(((.97,FAT),(.80,MEAT),(.52,CUT),(.22,BONE),(.09,MEAT))):
        column('cut_'+p,[(y+.002+k*.003,x,z,rx*f,rz*f),(y+.005+k*.003,x,z,rx*f,rz*f)],col)

def build_svinota():
    for p,a,b in zip(('rear','body','neck','head'),CUTS,CUTS[1:]):
        skin(p,[ring(z) for z in np.linspace(a,b,max(8,int((b-a)*38)))],SKIN)
        if a>CUTS[0]: endcut(p,a,-1)
        if b<CUTS[-1]: endcut(p,b,1)
    # пятак
    y,ry,rx=at(1.46)
    skin('head',[ring(1.455,1.0),ring(1.485,1.07),ring(1.505,.98),ring(1.50,.55),ring(1.497,.02)],SNOUT,False)
    for s in (-1,1):
        disc('head',s*.046,y+.005,1.512,.024,.038,DARK,16)
        # глаз: маленький, с веком и светлыми ресницами
        z,ey=1.045,1.035; x=side(z,ey,s)
        tube('head',[(x-s*.028,ey,z,.030),(x+s*.006,ey,z+.004,.028)],EYE,16,1)
        tube('head',[(x-s*.002,ey+.016,z-.048,.008),(x+s*.012,ey+.036,z,.017),(x-s*.004,ey+.018,z+.050,.007)],LID,9,5)
        tube('head',[(x-s*.006,ey-.018,z-.040,.006),(x+s*.008,ey-.032,z,.010),(x-s*.006,ey-.014,z+.042,.005)],LID,8,4)
        for k in range(6):
            zz=z-.03+k*.012; tube('head',[(x+s*.022,ey+.030,zz,.0028),(x+s*.052,ey+.020,zz+.012,.0005)],HAIR,4,1)
        tube('head',[(x+s*.022,ey+.008,z+.012,.005),(x+s*.026,ey+.008,z+.012,.004)],(235,225,215),6,1)
        # большие уши, смотрят вперёд
        leaf('head',[(s*.155,1.12,.92,.085,.028),(s*.235,1.27,.94,.135,.022),(s*.29,1.38,1.01,.105,.017),
                     (s*.31,1.43,1.10,.050,.012),(s*.315,1.43,1.16,.006,.006)],SKIN,EARIN)
        # рот и складки на шее
        tube('head',[(side(q,h,s)*.995,h,q,r) for q,h,r in ((1.05,.775,.004),(1.16,.755,.010),(1.28,.735,.009),(1.40,.715,.007),(1.455,.715,.004))],(132,74,72),8,5)
    # зад: хвост крючком
    tube('rear',[(0,.99,-1.02,.034),(0,1.03,-1.12,.027),(.06,.99,-1.15,.021),(.05,.90,-1.15,.018),(-.01,.89,-1.16,.014),(-.02,.94,-1.18,.010),(.01,.96,-1.20,.004)],SKIN,14,7)
    # ноги
    for name,s in (('leg_fl',1),('leg_fr',-1)):
        column(name,[(.86,s*.22,.36,.10,.17),(.70,s*.27,.37,.135,.19),(.52,s*.265,.38,.115,.145),(.36,s*.255,.40,.080,.094),
                     (.28,s*.255,.41,.074,.086),(.17,s*.255,.40,.056,.064),(.10,s*.255,.42,.065,.074),(.065,s*.255,.43,.058,.068)],SKIN)
    for name,s in (('leg_bl',1),('leg_br',-1)):
        column(name,[(.94,s*.18,-.66,.12,.22),(.74,s*.27,-.67,.145,.27),(.55,s*.275,-.70,.125,.21),(.40,s*.27,-.80,.078,.110),
                     (.32,s*.27,-.83,.070,.095),(.19,s*.27,-.78,.056,.066),(.11,s*.27,-.74,.064,.072),(.065,s*.27,-.73,.058,.066)],SKIN)
    for name,x,z in (('leg_fl',.255,.43),('leg_fr',-.255,.43),('leg_bl',.27,-.73),('leg_br',-.27,-.73)):
        for t in (-1,1):   # раздвоенное копыто и задние пальчики
            column(name,[(.09,x+t*.030,z+.004,.033,.056),(.05,x+t*.034,z+.016,.039,.068),(.0,x+t*.038,z+.026,.043,.078)],HOOF,16)
            tube(name,[(x+t*.045,.13,z-.062,.020),(x+t*.055,.085,z-.085,.006)],HOOF2,8,2)
    for s,n in ((1,'l'),(-1,'r')):
        legcut('leg_f'+n,.86,s*.22,.36,.10,.17); legcut('leg_b'+n,.94,s*.18,-.66,.12,.22)
    # редкая щетина по хребту
    for z in np.linspace(-.80,.88,150):
        yc,ry,rx=at(z); x=rng.uniform(-.13,.13); y=yc+ry*(1-abs(x/rx)**2.15)**.45-.006
        tube('body' if -.42<z<.55 else 'rear' if z<=-.42 else 'neck' if z<.86 else 'head',
             [(x,y,z,.0035),(x*1.08,y+rng.uniform(.03,.065),z-rng.uniform(.03,.06),.0004)],HAIR,3,1)
    paint()

def mix(a,b,t): return a+(np.array(b,float)-a)*np.clip(t,0,1)
def tone(q,kind):
    """бледно-розовая кожа с пятнами, румянцем и грязью на ногах"""
    x,y,z=q
    n=(np.sin(9*x+4*y)*np.sin(7*z-5*y)+.6*np.sin(23*z+11*x)*np.sin(19*y-7*z)+.4*np.sin(47*x-31*z)*np.sin(41*y+13*x))/2
    c=np.array((224,170,152),float)
    c=mix(c,(238,196,176),(.62-y)*2.2)                  # светлое брюхо
    c=mix(c,(208,138,130),(z-1.16)*4)                   # рыло
    c=mix(c,(198,130,124),n*.75); c=mix(c,(240,194,172),-n*.6)
    if kind==EARIN: c=mix(c,(206,116,118),.75)
    mud=(.40-y)*3.4+n*.9
    if y<.5: c=mix(c,(120,92,68),mud*.8)
    return tuple(int(v) for v in c)
def paint():
    for p in parts:
        parts[p]=[(a,b,c,tone((a+b+c)/3,col) if col in (SKIN,EARIN) else col) for a,b,c,col in parts[p]]
'''
exec(CODE,base)

APART={'head':(0,.06,.55),'neck':(0,.03,.27),'body':(0,0,0),'rear':(0,0,-.40),
       'leg_fl':(.34,-.34,.14),'leg_fr':(-.34,-.34,.14),'leg_bl':(.34,-.34,-.24),'leg_br':(-.34,-.34,-.24)}
def build_whole():
    base['build_svinota']()
    for p in [p for p in base['parts'] if p.startswith('cut_')]: del base['parts'][p]

def build_apart():
    base['build_svinota']()
    for p in list(base['parts']):
        o=np.array(APART[p.replace('cut_','')]); base['parts'][p]=[(a+o,b+o,c+o,col) for a,b,c,col in base['parts'][p]]

if __name__=="__main__":
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',38)
    out=Image.new('RGB',(1800,2600),(52,58,66)); d=ImageDraw.Draw(out)
    def put(fn,yaw,pitch,size,x,y,label):
        im,n=base['shot'](fn,size,yaw,pitch)
        box=im.point(lambda v:v).convert('RGB'); a=np.array(box); m=np.any(np.abs(a.astype(int)-(52,58,66))>2,axis=2)
        ys=np.where(m.any(1))[0]; crop=im.crop((0,ys[0],size,ys[-1]+1)); out.paste(crop,(x,y))
        d.text((x+size//2,y+crop.height+36),label,fill=(240,240,240),font=font,anchor='mm')
        print(label,n,crop.height); return y+crop.height+90
    y=put(build_whole,-.80,.18,1300,250,30,'Целая')
    y2=put(build_whole,-np.pi/2,0,1060,30,y,'Сбоку')
    y3=put(build_whole,0,.04,640,1130,y,'Морда')
    y=put(build_apart,-1.0,.28,1300,250,max(y2,y3),'Разобранная')
    out.crop((0,0,1800,y)).save('/home/claude/model/svinota_preview.png')
