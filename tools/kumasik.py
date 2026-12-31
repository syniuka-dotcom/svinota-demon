import numpy as np
from PIL import Image, ImageDraw
SKIN=(214,160,122); SKIN2=(196,130,104); HAIR=(70,45,30); CAP=(72,76,82); SHIRT=(236,232,218)
RED=(176,36,36); BLACK=(30,28,28); PANTS=(100,68,44); BOOT=(42,52,44); APRON=(126,82,48); STAIN=(112,30,28); WHITE=(240,240,235)
parts={}
rng=np.random.default_rng(7)
def tri(p,a,b,c,col): parts.setdefault(p,[]).append((np.array(a,float),np.array(b,float),np.array(c,float),col))
def loft(p,rings,col,n=8,cap=True,phase=0.5):
    """rings: (y,rx,rz,cx,cz)"""
    V=[]
    for y,rx,rz,cx,cz in rings:
        a=(np.arange(n)+phase)/n*2*np.pi
        V.append(np.stack([cx+rx*np.sin(a),np.full(n,y),cz+rz*np.cos(a)],1))
    for k in range(len(V)-1):
        A,B=V[k],V[k+1]
        for i in range(n):
            j=(i+1)%n
            tri(p,A[i],A[j],B[j],col); tri(p,A[i],B[j],B[i],col)
    if cap:
        for R,up in ((V[0],False),(V[-1],True)):
            c=R.mean(0)
            for i in range(n):
                j=(i+1)%n
                tri(p,c,R[i],R[j],col) if up else tri(p,c,R[j],R[i],col)
def limb(p,pts,col,n=6):
    """tube along points (x,y,z,r), ordered bottom to top"""
    loft(p,[(y,r,r,x,z) for x,y,z,r in pts],col,n)
def front(p,a,b,c,col):
    if np.cross(np.subtract(b,a),np.subtract(c,a))[2]<0: b,c=c,b
    tri(p,a,b,c,col)
def quad(p,a,b,c,d,col): front(p,a,b,c,col); front(p,a,c,d,col)
def box(p,c,s,col):
    x,y,z=c; w,h,d=[v/2 for v in s]
    loft(p,[(y-h,w*2**.5,d*2**.5,x,z),(y+h,w*2**.5,d*2**.5,x,z)],col,4)
def spline(K,sub):
    K=np.array(K,float); out=[]
    for i in range(len(K)-1):
        p0,p1,p2,p3=K[max(i-1,0)],K[i],K[i+1],K[min(i+2,len(K)-1)]
        for t in np.arange(sub)/sub:
            out.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    out.append(K[-1]); return np.array(out)
def skin(p,V,col,cap=True):
    n=len(V[0])
    for A,B in zip(V,V[1:]):
        for i in range(n):
            j=(i+1)%n
            tri(p,A[i],A[j],B[j],col); tri(p,A[i],B[j],B[i],col)
    if cap:
        for R,up in ((V[0],False),(V[-1],True)):
            c=np.mean(R,0)
            for i in range(n):
                j=(i+1)%n
                tri(p,c,R[i],R[j],col) if up else tri(p,c,R[j],R[i],col)
def tube(p,pts,col,n=12,sub=3,cap=True):
    """круглая трубка вдоль пути (x,y,z,r), кольца перпендикулярны пути"""
    P=spline(pts,sub); V=[]
    for i,q in enumerate(P):
        d=P[min(i+1,len(P)-1),:3]-P[max(i-1,0),:3]; d/=np.linalg.norm(d)
        u=np.cross([0,0,1.],d); u/=np.linalg.norm(u); v=np.cross(d,u)
        a=np.arange(n)/n*2*np.pi
        V.append([q[:3]+q[3]*(np.cos(t)*u+np.sin(t)*v) for t in a])
    skin(p,V,col,cap)
def ringsoft(p,keys,col,n=16,sub=3,cap=True):
    V=[]
    for y,rx,rz,cx,cz in spline(keys,sub):
        a=(np.arange(n)+.5)/n*2*np.pi
        V.append([np.array((cx+rx*np.sin(t),y,cz+rz*np.cos(t))) for t in a])
    skin(p,V,col,cap)

# ноги и сапоги
for side,s in (('leg_left',1),('leg_right',-1)):
    tube(side,[(s*.14,.30,0,.092),(s*.135,.45,.005,.10),(s*.13,.55,.012,.105),(s*.125,.70,0,.122),(s*.11,.90,0,.14)],PANTS)
    tube(side,[(s*.147,.03,.01,.10),(s*.146,.16,0,.095),(s*.142,.28,-.008,.115),(s*.14,.37,0,.118)],BOOT)
    tube(side,[(s*.14,.355,0,.126),(s*.14,.385,0,.126)],BOOT,sub=1)
    ringsoft(side,[(0,.105,.16,s*.148,.07),(.05,.11,.155,s*.148,.07),(.11,.09,.11,s*.148,.05),(.15,.07,.08,s*.147,.02)],BOOT,14,2)
# торс с трапециями
TORSO=[(.80,.22,.16,0,0),(.92,.245,.19,0,.02),(1.06,.235,.19,0,.025),(1.20,.26,.185,0,.012),(1.32,.30,.19,0,0),(1.41,.29,.165,0,-.005),(1.47,.20,.125,0,-.01),(1.52,.095,.09,0,-.005)]
ringsoft('body',TORSO,SHIRT,20)
ringsoft('body',[(.855,.247,.185,0,.012),(.895,.253,.196,0,.018),(.935,.258,.200,0,.022)],BLACK,20,1,False)
TS=spline(TORSO,12)
def chest(x,y):
    i=np.argmin(abs(TS[:,0]-y)); _,rx,rz,_,cz=TS[i]
    return cz+rz*np.sqrt(max(0,1-(x/rx)**2))
def diamond(p,x,y,z,w,h,col):
    quad(p,(x-w,y,z),(x,y-h,z),(x+w,y,z),(x,y+h,z),col)
# вышивка и воротник
for k in range(10):
    y=1.445-k*.034
    for x,col in ((-.032,RED),(0,BLACK if k%2 else RED),(.032,RED)):
        diamond('body',x,y,chest(x,y)+.008,.016,.017,col)
for sx in (-1,1):
    t=[(sx*.005,1.485,.115),(sx*.09,1.515,.10),(sx*.06,1.455,.14)]
    front('body',*t,RED)
# фартук облегает тело
def apron_z(x,y): return (chest(x,y) if y>.92 else .222-(.92-y)*.02-x*x*.4)+.016
ys=np.linspace(.42,1.19,18)
def half(y): return float(np.interp(y,[.42,.66,.92,1.19],[.21,.22,.20,.135]))
G=[[np.array((u*half(y),y,apron_z(u*half(y),y))) for u in np.linspace(-1,1,9)] for y in ys]
for A,B in zip(G,G[1:]):
    for i in range(8): quad('body',A[i],A[i+1],B[i+1],B[i],APRON)
for sx in (-1,1):
    path=[(sx*.12,y) for y in np.linspace(1.185,1.45,7)]
    for (x1,y1),(x2,y2) in zip(path,path[1:]):
        quad('body',(x1-.018,y1,chest(x1,y1)+.014),(x1+.018,y1,chest(x1,y1)+.014),(x2+.018,y2,chest(x2,y2)+.014),(x2-.018,y2,chest(x2,y2)+.014),APRON)
for pts in (((-.11,.72),(-.02,.66),(-.07,.83)),((.05,.56),(.13,.62),(.09,.50)),((.06,1.02),(.12,.97),(.04,.93))):
    front('body',*[(x,y,apron_z(x,y)+.008) for x,y in pts],STAIN)
# руки: плечо выходит из торса
for side,s in (('arm_left',1),('arm_right',-1)):
    tube(side,[(s*.17,1.39,-.005,.075),(s*.27,1.37,-.005,.098),(s*.33,1.30,0,.095),(s*.385,1.18,0,.086),(s*.425,1.10,0,.090),(s*.47,.98,.01,.070)],SHIRT,14)
    tube(side,[(s*.456,1.018,.01,.081),(s*.47,.98,.011,.080)],RED,14,1)
    tube(side,[(s*.465,.99,.01,.052),(s*.485,.93,.018,.050)],SKIN,10,1)
    tube(side,[(s*.485,.94,.02,.050),(s*.505,.89,.028,.073),(s*.52,.845,.035,.066)],SKIN,10)
    for k,dz in enumerate((-.012,.018,.048,.075)):
        tube(side,[(s*.515,.855,dz,.020),(s*.535,.80,dz+.004,.018),(s*.515,.765,dz+.004,.014)],SKIN,6,2)
    tube(side,[(s*.49,.91,.065,.028),(s*.485,.86,.10,.022),(s*.49,.82,.11,.015)],SKIN,7,2)
# шея
tube('head',[(0,1.47,-.01,.092),(0,1.58,.005,.088)],SKIN,14,2)
# голова: (y, полуширина, перед, зад, квадратность)
HEAD=[(1.515,.050,.165,.000,.9),(1.545,.100,.182,.075,.75),(1.585,.138,.176,.125,.72),(1.625,.150,.170,.148,.8),(1.675,.172,.176,.165,.85),
      (1.715,.165,.162,.175,.85),(1.745,.170,.188,.180,.8),(1.79,.172,.180,.178,.9),(1.84,.148,.140,.150,1),(1.875,.09,.08,.09,1)]
HS=spline(HEAD,3)
def pw(v,e): return np.sign(v)*abs(v)**e
V=[]
for y,w,f,bk,e in HS:
    V.append([np.array((w*pw(np.sin(t),e),y,(f if np.cos(t)>0 else bk)*pw(np.cos(t),e))) for t in (np.arange(24))/24*2*np.pi])
skin('head',V,SKIN)
def face(x,y):
    i=np.searchsorted(HS[:,0],y).clip(1,len(HS)-1)
    a,b=HS[i-1],HS[i]; _,w,f,_,e=a+(b-a)*((y-a[0])/(b[0]-a[0]))
    c=max(0,1-min(1,abs(x)/w)**(2/e))
    return f*c**(e/2)
def decal(pts,col,off):
    q=[(x,y,face(x,y)+off) for x,y in pts]
    for i in range(1,len(q)-1): front('head',q[0],q[i],q[i+1],col)
for s in (-1,1):
    tube('head',[(s*.162,1.655,-.005,.018),(s*.188,1.69,-.015,.036),(s*.198,1.725,-.02,.040),(s*.175,1.755,-.012,.020)],SKIN2,9,2)
    x=s*.068
    decal([(x-.040,1.705),(x-.012,1.690),(x+.022,1.692),(x+.040,1.708),(x+.014,1.722),(x-.020,1.720)],WHITE,.008)
    decal([(x-.012,1.706),(x,1.693),(x+.012,1.706),(x,1.719)],BLACK,.013)
    decal([(x-.044,1.706),(x-.018,1.724),(x+.016,1.727),(x+.044,1.710),(x+.016,1.718),(x-.016,1.716)],SKIN2,.015)
    decal([(x-.04,1.680),(x,1.662),(x+.04,1.681),(x,1.673)],SKIN2,.006)
    tube('head',[(s*.018,1.732,face(.018,1.732)+.008,.010),(s*.065,1.748,face(.065,1.748)+.010,.016),(s*.122,1.736,face(.122,1.736)+.004,.006)],HAIR,7,3)
    tube('head',[(0,1.618,.195,.022),(s*.055,1.615,.198,.032),(s*.115,1.585,.170,.025),(s*.158,1.545,.140,.014),(s*.19,1.555,.115,.003)],HAIR,9,3)
# нос
tube('head',[(0,1.738,.172,.017),(0,1.69,.198,.021),(0,1.652,.222,.033),(0,1.635,.195,.022)],SKIN2,10,3)
for s in (-1,1): tube('head',[(s*.030,1.662,.190,.016),(s*.034,1.642,.200,.018),(s*.028,1.628,.180,.010)],SKIN2,8,2)
decal([(-.042,1.578),(-.016,1.567),(.016,1.567),(.042,1.578),(.012,1.583),(-.012,1.583)],STAIN,.008)
# волосы и кепка
ringsoft('head',[(1.66,.11,.07,0,-.12),(1.72,.175,.11,0,-.085),(1.79,.183,.15,0,-.04),(1.83,.18,.18,0,-.01)],HAIR,18,2,False)
ringsoft('head',[(1.812,.188,.19,0,-.002),(1.845,.212,.218,0,.006),(1.875,.232,.238,0,.012),(1.915,.21,.218,0,-.006),(1.948,.13,.14,0,-.02),(1.96,.03,.03,0,-.025)],CAP,20,2)
ringsoft('head',[(1.810,.192,.194,0,-.002),(1.838,.200,.204,0,.002)],BLACK,20,1,False)
U=np.linspace(-1,1,11)
inner=[np.array((u*.155,1.838,.19*np.sqrt(1-(u*.8)**2))) for u in U]
outer=[np.array((u*.125,1.808-.012*u*u,.17+.12*np.sqrt(max(0,1-(u*.85)**2)))) for u in U]
for i in range(10):
    quad('head',inner[i],outer[i],outer[i+1],inner[i+1],CAP)
    d=np.array((0,-.016,0)); quad('head',outer[i],outer[i]+d,outer[i+1]+d,outer[i+1],BLACK)
# лёгкая неровность, чтобы грани читались
def jit(v):
    k=np.round(v*1000).astype(int)
    h=np.sin(k@np.array([12.9898,78.233,37.719]))*43758.5453
    return v+((h*np.array([1,7.13,3.77]))%1-.5)*.005
for p in parts: parts[p]=[(jit(a),jit(b),jit(c),col) for a,b,c,col in parts[p]]

def render(yaw,W=600,H=1000):
    W*=2;H*=2
    img=np.zeros((H,W,3),np.uint8); img[:]=(52,58,66); zb=np.full((H,W),-1e9)
    c,s=np.cos(yaw),np.sin(yaw); R=np.array([[c,0,s],[0,1,0],[-s,0,c]])
    L=np.array([-.45,.55,.7]); L/=np.linalg.norm(L)
    for fs in parts.values():
        for a,b,cc,col in fs:
            V=np.array([R@a,R@b,R@cc]); nr=np.cross(V[1]-V[0],V[2]-V[0]); ln=np.linalg.norm(nr)
            if ln<1e-9: continue
            nr/=ln
            if nr[2]<0: nr=-nr
            sh=.42+.68*max(0,nr@L)
            sc=H*.46
            X=W/2+V[:,0]*sc; Y=H*.95-V[:,1]*sc; Z=V[:,2]
            x0,x1=max(int(X.min()),0),min(int(X.max())+2,W); y0,y1=max(int(Y.min()),0),min(int(Y.max())+2,H)
            den=(Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
            if x1<=x0 or y1<=y0 or abs(den)<1e-9: continue
            gx,gy=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5)
            w0=((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/den
            w1=((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/den
            w2=1-w0-w1
            z=w0*Z[0]+w1*Z[1]+w2*Z[2]
            m=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)&(z>zb[y0:y1,x0:x1])
            zb[y0:y1,x0:x1][m]=z[m]
            img[y0:y1,x0:x1][m]=np.clip(np.array(col)*sh,0,255)
    return Image.fromarray(img).resize((W//2,H//2),Image.LANCZOS)
def export(path):
    with open(path,'w') as f:
        for name,fs in parts.items():
            for a,b,c,col in fs:
                f.write(name+' '+' '.join('%.4f'%v for v in (*a,*b,*c))+' %02x%02x%02x\n'%col)
if __name__=="__main__":
    export('src/main/resources/assets/svinotademon/models/kumasik.tris')
    print(sum(map(len,parts.values())),'triangles')
