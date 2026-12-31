"""Low-poly предметы: мангал, спички, Капа. Использует функции из kumasik.py."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
src = open('tools/kumasik.py').read()
exec(src[:src.index('# ноги и сапоги')])          # палитра и примитивы

def tube(p,pts,col,n=12,sub=3,cap=True):
    """как в kumasik.py, но работает и для трубок вдоль оси Z"""
    P=spline(pts,sub); V=[]
    for i,q in enumerate(P):
        d=P[min(i+1,len(P)-1),:3]-P[max(i-1,0),:3]; d/=np.linalg.norm(d)
        ref=[0,0,1.] if abs(d[2])<.9 else [0,1.,0]
        u=np.cross(ref,d); u/=np.linalg.norm(u); v=np.cross(d,u)
        V.append([q[:3]+q[3]*(np.cos(t)*u+np.sin(t)*v) for t in np.arange(n)/n*2*np.pi])
    skin(p,V,col,cap)

METAL=(70,72,78); DARK=(34,34,38); STEEL=(176,184,190); COPPER=(190,108,62); BRASS=(205,162,70)
COAL=(36,30,30); EMBER=(232,100,30); FIRE=(255,170,30); YELLOW=(255,230,90); MEAT=(150,62,48)
WOOD=(204,162,104); HEAD_=(176,40,32); BOX=(46,86,150); BOXSIDE=(120,62,40); PAPER=(232,226,206)
GLASS=(160,205,205); LIQUID=(214,226,226)

def build_mangal(lit=True):
    box('base',(0,.50,0),(1.20,.04,.55),METAL)
    for z in (-.265,.265): box('base',(0,.63,z),(1.20,.26,.025),METAL)
    for x in (-.59,.59): box('base',(x,.63,0),(.025,.26,.55),METAL)
    for x in np.linspace(-.42,.42,6):
        for z in (-.281,.281): box('base',(x,.60,z),(.05,.07,.006),DARK)
    for x in (-.54,.54):
        for z in (-.22,.22): tube('base',[(x*1.08,0,z*1.15,.028),(x,.50,z,.028)],DARK,8,1)
    box('base',(0,.17,0),(1.12,.025,.025),DARK)
    if not lit: return
    for i in range(70):
        x,z=rng.uniform(-.53,.53),rng.uniform(-.21,.21); r=rng.uniform(.035,.06)
        ringsoft('fire',[(.52,r*.4,r*.4,x,z),(.55,r,r,x,z),(.59,r*.4,r*.4,x,z)],EMBER if i%3==0 else COAL,6,1)
    for i in range(11):
        x,z=-.45+i*.09,rng.uniform(-.12,.12); h=rng.uniform(.20,.34)
        tube('fire',[(x,.56,z,.03),(x+.015,.56+h*.4,z,.055),(x-.01,.56+h,z,.003)],FIRE,7,3)
        tube('fire',[(x,.56,z+.04,.015),(x,.56+h*.3,z+.05,.03),(x,.56+h*.65,z+.04,.002)],YELLOW,6,3)

def build_matches():
    head=(178,36,30); tip=(222,80,48); paper=(238,230,208); red=(186,44,36); inner=(214,190,150)
    def match(a,b):
        a,b=np.array(a,float),np.array(b,float); d=(b-a)/np.linalg.norm(b-a)
        tube('s',[(*a,.017),(*b,.017)],WOOD,4,1)
        pts=[(-.01,.022),(.02,.034),(.055,.032),(.08,.008)]
        tube('s',[(*(b+d*t),r) for t,r in pts],head,10,3)
    # футляр: верх, низ и чиркаши по бокам
    for y in (.008,.212): box('s',(-.16,y,0),(.66,.016,.50),BOX)
    for z in (-.245,.245):
        box('s',(-.16,.11,z),(.66,.19,.012),(96,56,38))
        for i in range(90):
            x,y=rng.uniform(-.46,.14),rng.uniform(.035,.185); q=np.sign(z)*.254
            tri('s',(x,y,q),(x+.012,y+.004,q),(x+.004,y+.013,q),(150,100,70))
    # этикетка с пламенем
    box('s',(-.16,.223,0),(.54,.006,.38),paper)
    box('s',(-.16,.228,0),(.50,.004,.34),red)
    def flat(pts,y,col):
        for i in range(1,len(pts)-1): tri('s',(pts[0][0],y,pts[0][1]),(pts[i][0],y,pts[i][1]),(pts[i+1][0],y,pts[i+1][1]),col)
    flat([(-.16,.12),(-.25,.06),(-.23,-.03),(-.15,-.13),(-.13,-.04),(-.08,-.07),(-.07,.05)],.233,FIRE)
    flat([(-.16,.11),(-.205,.06),(-.165,-.035),(-.115,.055)],.235,YELLOW)
    # выдвинутый лоток
    box('s',(.27,.035,0),(.36,.016,.46),inner)
    for z in (-.224,.224): box('s',(.27,.10,z),(.36,.13,.012),inner)
    box('s',(.45,.10,0),(.016,.13,.46),inner)
    for i,z in enumerate(np.linspace(-.18,.18,9)):
        x=rng.uniform(-.02,.02)
        match((.02,.085+(i%2)*.012,z),(.33+x,.085+(i%2)*.012,z))
    # горящая спичка перед коробком
    match((.20,.02,.55),(-.30,.30,.45))
    tube('s',[(-.34,.32,.44,.03),(-.40,.39,.43,.085),(-.39,.49,.43,.06),(-.36,.60,.43,.004)],FIRE,9,4)
    tube('s',[(-.36,.34,.50,.012),(-.38,.40,.515,.04),(-.37,.50,.48,.003)],YELLOW,7,4)

def build_kapa(lit=True):
    # печка
    for x in (-.42,-.02):
        for z in (-.18,.18): box('base',(x,.09,z),(.05,.18,.05),DARK)
    box('base',(-.22,.19,0),(.52,.04,.46),METAL)
    if lit:
        for dx,dz,h in ((0,0,.13),(-.13,.12,.20),(.13,.12,.17),(-.14,-.1,.16),(.12,-.12,.19),(0,.19,.22)):
            tube('fire',[(-.22+dx,.215,dz,.02),(-.22+dx,.215+h*.45,dz,.05),(-.22+dx*1.15,.215+h,dz*1.15,.002)],FIRE,8,3)
    # бак
    ringsoft('base',[(.33,.20,.20,-.22,0),(.37,.25,.25,-.22,0),(.55,.265,.265,-.22,0),(.80,.25,.25,-.22,0),(.88,.19,.19,-.22,0),(.92,.09,.09,-.22,0),(1.0,.07,.07,-.22,0)],STEEL,20,3)
    for y,r in ((.42,.262),(.76,.262)): ringsoft('base',[(y,r,r,-.22,0),(y+.035,r,r,-.22,0)],METAL,20,1,False)
    ringsoft('base',[(1.0,.09,.09,-.22,0),(1.035,.09,.09,-.22,0)],BRASS,16,1)
    # манометр
    tube('base',[(-.22,.66,.24,.085),(-.22,.66,.30,.085)],BRASS,16,1)
    tube('base',[(-.22,.66,.30,.066),(-.22,.66,.306,.066)],PAPER,16,1)
    tri('base',(-.232,.655,.312),(-.208,.655,.312),(-.19,.712,.312),HEAD_)
    # медная трубка к змеевику
    tube('base',[(-.22,1.02,0,.03),(-.20,1.17,0,.03),(-.05,1.23,0,.03),(.18,1.17,0,.03),(.34,1.05,0,.03),(.38,.90,0,.03)],COPPER,10,5)
    # ведро-холодильник и змеевик
    for x,z in ((.28,-.1),(.48,-.1),(.28,.1),(.48,.1)): box('base',(x,.11,z),(.035,.22,.035),DARK)
    ringsoft('base',[(.22,.15,.15,.38,0),(.52,.175,.175,.38,0)],(92,108,128),18,2)
    ringsoft('base',[(.52,.185,.185,.38,0),(.545,.185,.185,.38,0)],METAL,18,1,False)
    coil=[(.38+.11*np.cos(t),.90-t*.0175,.11*np.sin(t),.022) for t in np.linspace(0,6*np.pi,37)]
    tube('base',coil,COPPER,8,2)
    tube('base',[(.49,.57,0,.02),(.56,.40,.08,.02),(.55,.30,.22,.02),(.53,.27,.26,.02)],COPPER,8,4)
    # банка
    ringsoft('base',[(0,.075,.075,.52,.28),(.02,.095,.095,.52,.28),(.17,.095,.095,.52,.28),(.205,.06,.06,.52,.28),(.235,.065,.065,.52,.28)],GLASS,16,2)
    ringsoft('base',[(.03,.098,.098,.52,.28),(.10,.098,.098,.52,.28)],LIQUID,16,1)

def shot(build,size=640,yaw=-.45,pitch=.38):
    parts.clear(); build()
    c,s=np.cos(yaw),np.sin(yaw); Y=np.array([[c,0,s],[0,1,0],[-s,0,c]])
    c,s=np.cos(pitch),np.sin(pitch); X=np.array([[1,0,0],[0,c,-s],[0,s,c]])
    M=X@Y; L=np.array([-.45,.55,.7]); L/=np.linalg.norm(L)
    T=[(np.array([M@a,M@b,M@cc]),col) for fs in parts.values() for a,b,cc,col in fs]
    P=np.concatenate([v for v,_ in T]); lo,hi=P.min(0),P.max(0); W=size*2
    sc=W*.86/max(hi[0]-lo[0],hi[1]-lo[1]); mid=(lo+hi)/2
    img=np.zeros((W,W,3),np.uint8); img[:]=(52,58,66); zb=np.full((W,W),-1e9)
    for V,col in T:
        nr=np.cross(V[1]-V[0],V[2]-V[0]); ln=np.linalg.norm(nr)
        if ln<1e-10: continue
        nr/=ln
        if nr[2]<0: nr=-nr
        sh=1.0 if col in (FIRE,YELLOW,EMBER) else .42+.68*max(0,nr@L)
        x=W/2+(V[:,0]-mid[0])*sc; y=W/2-(V[:,1]-mid[1])*sc; z=V[:,2]
        x0,x1=max(int(x.min()),0),min(int(x.max())+2,W); y0,y1=max(int(y.min()),0),min(int(y.max())+2,W)
        den=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if x1<=x0 or y1<=y0 or abs(den)<1e-9: continue
        gx,gy=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5)
        w0=((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/den
        w1=((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/den
        w2=1-w0-w1; d=w0*z[0]+w1*z[1]+w2*z[2]
        m=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)&(d>zb[y0:y1,x0:x1])
        zb[y0:y1,x0:x1][m]=d[m]; img[y0:y1,x0:x1][m]=np.clip(np.array(col)*sh,0,255)
    return Image.fromarray(img).resize((size,size),Image.LANCZOS), len(T)

def export():
    """модели для игры и значки для экрана"""
    A='src/main/resources/assets/svinotademon/'
    for name,fn in (('mangal',build_mangal),('kapa',build_kapa),('matches',build_matches)):
        im,_=shot(fn,256,pitch=.55)
        im=np.array(im.convert('RGBA')); im[(np.abs(im[:,:,:3].astype(int)-(52,58,66)).sum(2)<4),3]=0
        Image.fromarray(im).resize((64,64),Image.LANCZOS).save(A+('textures/item/' if name=='matches' else 'textures/gui/')+name+'.png')
        if name=='matches': continue
        parts.clear(); fn()
        with open(A+f'models/{name}.tris','w') as f:
            for part,fs in parts.items():
                for a,b,c,col in fs:
                    f.write(part+' '+' '.join('%.4f'%v for v in (*a,*b,*c))+' %02x%02x%02x\n'%col)
        print(name,{p:len(v) for p,v in parts.items()})

if __name__=="__main__":
    export()
