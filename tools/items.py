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
    """части: base (неподвижное), pot (трясётся), needle, drop, fire"""
    CU=[(196,108,60),(182,96,52),(210,122,70)]; CUD=(128,66,38); BR=(214,170,76); WD=(132,88,48); WD2=(108,70,38); HOOP=(64,62,66)
    BRICK=[(148,66,48),(128,56,42),(164,80,56)]; cx=-.26
    def ring(p,y,r,col,h=.028,x=cx,z=0,n=28): ringsoft(p,[(y,r,r,x,z),(y+h,r,r,x,z)],col,n,1,True)
    def rivets(p,y,r,n=26,col=BR):
        for t in np.arange(n)/n*2*np.pi:
            x,z=cx+r*np.sin(t),r*np.cos(t)
            ringsoft(p,[(y-.012,.002,.002,x,z),(y,.014,.014,x,z),(y+.012,.002,.002,x,z)],col,6,1)
    # кирпичная печка с дверцей
    for row in range(3):
        n=14
        for i in range(n):
            t=(i+.5*(row%2))/n*2*np.pi
            if row<2 and abs(np.angle(np.exp(1j*t)))<.42: continue
            r=.30; w=.060
            a_=np.array((cx+r*np.sin(t),0,r*np.cos(t))); tg=np.array((np.cos(t),0,-np.sin(t)))*w
            y=row*.075+.036
            tube('base',[(*(a_-tg+(0,y,0)),.045),(*(a_+tg+(0,y,0)),.045)],BRICK[(i+row)%3],4,1)
    ring('base',.225,.335,METAL,.030)
    if lit:
        for dx,dz,h in ((0,.06,.17),(-.11,.08,.13),(.11,.08,.14),(-.16,-.06,.11),(.15,-.08,.12),(0,.17,.19),(0,-.12,.12)):
            tube('fire',[(cx+dx,.02,dz,.03),(cx+dx,.02+h*.45,dz,.055),(cx+dx*1.1,.02+h,dz*1.1,.002)],FIRE,8,3)
            tube('fire',[(cx+dx,.02,dz+.035,.015),(cx+dx,.02+h*.3,dz+.04,.028),(cx+dx,.02+h*.65,dz+.035,.002)],YELLOW,6,3)
    # медный куб
    prof=[(.255,.22),(.29,.28),(.37,.315),(.52,.33),(.68,.315),(.78,.27),(.83,.21)]
    ringsoft('pot',[(y,r,r,cx,0) for y,r in prof],CU[0],32,5)
    for y,r in ((.36,.318),(.665,.321),(.79,.268)):
        ring('pot',y,r,BR,.024); rivets('pot',y+.012,r+.004)
    ringsoft('pot',[(.83,.225,.225,cx,0),(.855,.225,.225,cx,0)],BR,32,1)
    ringsoft('pot',[(y,r,r,cx,0) for y,r in ((.85,.20),(.92,.185),(.98,.13),(1.02,.085),(1.10,.075))],CU[2],28,4)
    ring('pot',1.095,.10,BR,.04)
    for t in np.arange(6)/6*2*np.pi:
        x,z=cx+.195*np.sin(t),.195*np.cos(t); box('pot',(x,.875,z),(.035,.05,.035),BR)
    # ручки
    for s_ in (-1,1):
        tube('pot',[(cx+s_*.31,.62,0,.022),(cx+s_*.40,.61,0,.022),(cx+s_*.41,.52,0,.022),(cx+s_*.31,.49,0,.022)],BR,10,5)
    # кран
    tube('pot',[(cx,.40,.30,.030),(cx,.40,.40,.026),(cx,.35,.42,.020)],BR,12,4)
    tube('pot',[(cx-.05,.45,.38,.012),(cx+.05,.45,.38,.012)],(170,40,34),8,1); tube('pot',[(cx,.40,.38,.012),(cx,.45,.38,.012)],BR,8,1)
    # манометр
    tube('pot',[(cx,.575,.30,.105),(cx,.575,.355,.105)],BR,28,1); tube('pot',[(cx,.575,.355,.084),(cx,.575,.362,.084)],PAPER,28,1)
    for t in np.linspace(-.25*np.pi,1.25*np.pi,11):
        c_,s_=np.cos(t),np.sin(t); col=(190,40,34) if t<.25 else BLACK if False else (36,32,30)
        tube('pot',[(cx+.058*c_,.575+.058*s_,.365,.004),(cx+.077*c_,.575+.077*s_,.365,.004)],col,5,1)
    tri('needle',(cx-.010,.575,.372),(cx+.010,.575,.372),(cx,.645,.372),(190,40,34))
    tube('needle',[(cx,.575,.365,.014),(cx,.575,.378,.014)],BRASS,10,1)
    # паропровод с сухопарником
    tube('base',[(cx,1.13,0,.038),(cx+.01,1.30,0,.038),(cx+.16,1.40,0,.038),(cx+.38,1.38,0,.036),(.24,1.27,0,.034),(.32,1.16,0,.032)],CU[1],14,8)
    ringsoft('base',[(y,r,r,cx+.27,0) for y,r in ((1.30,.03),(1.33,.075),(1.43,.075),(1.46,.03))],BR,18,3)
    # деревянная бочка-холодильник
    bx=.42
    for x_,z_ in ((-.12,-.12),(.12,-.12),(-.12,.12),(.12,.12)): box('base',(bx+x_,.15,z_),(.06,.30,.06),WD2)
    staves=22
    for i in range(staves):
        pts=[(y,r) for y,r in ((.29,.20),(.50,.235),(.72,.235),(.92,.205))]
        t0,t1=i/staves*2*np.pi,(i+.94)/staves*2*np.pi
        for (y0,r0),(y1,r1) in zip(pts,pts[1:]):
            q=[np.array((bx+r*np.sin(t),y,r*np.cos(t))) for r,t,y in ((r0,t0,y0),(r0,t1,y0),(r1,t1,y1),(r1,t0,y1))]
            tri('base',q[0],q[1],q[2],WD if i%2 else WD2); tri('base',q[0],q[2],q[3],WD if i%2 else WD2)
    for y,r in ((.33,.212),(.60,.243),(.86,.224)): ringsoft('base',[(y,r,r,bx,0),(y+.03,r,r,bx,0)],HOOP,28,1,False)
    ringsoft('base',[(.905,.196,.196,bx,0),(.91,.196,.196,bx,0)],(96,160,190),28,1)
    coil=[(bx+.125*np.cos(t),1.16-t*.0125,.125*np.sin(t),.026) for t in np.linspace(np.pi*.75,6.75*np.pi,70)]
    tube('base',[(.32,1.16,0,.030),coil[0]],CU[1],12,2)
    tube('base',coil,CU[0],12,2)
    tube('base',[coil[-1],(bx+.05,.50,.17,.026),(bx+.08,.42,.27,.024),(bx+.08,.37,.36,.022),(bx+.08,.31,.38,.018)],CU[1],12,6)
    # банка с горилкой
    jx,jz=bx+.08,.38
    ringsoft('base',[(y,r,r,jx,jz) for y,r in ((0,.085),(.02,.11),(.07,.11))],(205,222,214),24,2)
    ringsoft('base',[(y,r,r,jx,jz) for y,r in ((.07,.11),(.16,.11),(.20,.07),(.235,.068))],GLASS,24,3,False)
    ring('base',.23,.078,(150,175,176),.018,jx,jz,24)
    slab_y=.085
    box('base',(jx,slab_y,jz+.112),(.10,.07,.006),PAPER); tri('base',(jx-.025,.07,jz+.117),(jx+.025,.07,jz+.117),(jx,.11,jz+.117),(176,40,34))
    if lit:
        ringsoft('drop',[(.262,.002,.002,jx,jz),(.275,.018,.018,jx,jz),(.292,.010,.010,jx,jz),(.312,.001,.001,jx,jz)],LIQUID,10,3)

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
