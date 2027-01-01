"""Хата Кумасика, свинарник, погреб и лежащая Свинота. Запуск из корня проекта.
Единица модели = 1 блок, начало координат = точка сущности (центр клетки на уровне пола)."""
import numpy as np
sv={'__name__':'sv'}; exec(open('tools/svinota.py').read(),sv)
base=sv['base']; parts=base['parts']; shot=base['shot']
A='src/main/resources/assets/svinotademon/models/'
rnd=np.random.default_rng(7)

def tri(p,a,b,c,col): parts.setdefault(p,[]).append((np.array(a,float),np.array(b,float),np.array(c,float),tuple(int(v) for v in col)))
def quad(p,a,b,c,d,col): tri(p,a,b,c,col); tri(p,a,c,d,col)   # против часовой стрелки, если смотреть снаружи
def shade(col,k=.04): f=1+rnd.uniform(-k,k); return tuple(min(255,v*f) for v in col)
def box(p,x0,y0,z0,x1,y1,z1,col,k=.03):
    quad(p,(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1),shade(col,k))
    quad(p,(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0),shade(col,k))
    quad(p,(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),shade(col,k))
    quad(p,(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0),shade(col,k))
    quad(p,(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0),shade(col,k))
    quad(p,(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1),shade(col,k))
def cyl(p,x,y0,z,h,r,col,n=14,bulge=0.):
    rings=[[np.array((x+r*(1+bulge*np.sin(np.pi*j/6))*np.sin(t),y0+h*j/6,z+r*(1+bulge*np.sin(np.pi*j/6))*np.cos(t)))
            for t in np.arange(n)/n*2*np.pi] for j in range(7)]
    base['skin'](p,rings,col,True)
def stick(p,a,b,r,col,n=5): base['tube'](p,[(*a,r),(*b,r)],col,n,1)

WHITE=(238,234,222); CLAY=(190,150,110); BLUE=(52,104,176); GLASS=(110,150,176); WOOD=(146,102,62); DWOOD=(104,70,42)
STRAW=(206,168,78); RED=(176,44,40); BLACK=(40,34,32); GREEN=(96,130,58)

def wall(axis,at,a0,a1,y0,y1):
    """побелённая стена толщиной в блок, разбитая на куски чуть разного оттенка"""
    n=max(1,int(round(a1-a0)))
    for i in range(n):
        u0=a0+(a1-a0)*i/n; u1=a0+(a1-a0)*(i+1)/n
        if axis=='x': box('wall',u0,y0,at-.5,u1,y1,at+.5,WHITE,.02)
        else: box('wall',at-.5,y0,u0,at+.5,y1,u1,WHITE,.02)
def window(cx,cz,nx,nz):
    """окно на внешней или внутренней грани стены, (nx,nz) — куда смотрит"""
    u=np.array((nz,0,-nx),float); n=np.array((nx,0,nz),float); c=np.array((cx,0,cz),float)
    def slab(a0,a1,y0,y1,d,col):
        pts=[c+u*a+n*q for a in (a0,a1) for q in (0,d)]
        xs=[v[0] for v in pts]; zs=[v[2] for v in pts]; box('window',min(xs),y0,min(zs),max(xs),y1,max(zs),col,0)
    slab(-.55,.55,1.25,2.45,.03,GLASS)
    for a in (-.6,-.03,.52): slab(a,a+.08,1.2,2.5,.07,BLUE)
    for y in (1.18,1.85,2.45): slab(-.62,.62,y,y+.09,.08,BLUE)
    if abs(cz)>4 or abs(cx)>5:   # ставни только снаружи
        for s in (-1,1):
            slab(s*.64-.19,s*.64+.19,1.2,2.54,.05,BLUE); slab(s*.64-.04,s*.64+.04,1.55,2.2,.08,WHITE)

def build_house():
    # пол из досок, в дальнем левом углу дыра в погреб
    for i in range(27):
        z0=-3.5+i*7/27; z1=z0+7/27-.012
        col=shade((160,116,72),.12)
        x0=-3.5 if z0<-2.5 else -4.5
        quad('floor',(x0,.012,z1),(4.5,.012,z1),(4.5,.012,z0),(x0,.012,z0),col)
    quad('floor',(-.5,.014,4.5),(.5,.014,4.5),(.5,.014,3.5),(-.5,.014,3.5),DWOOD)
    # стены: клетки |x|=5 и |z|=4, дверь x=0 высотой 3
    wall('x',-4,-5.5,5.5,0,4)
    wall('x',4,-5.5,-.5,0,4); wall('x',4,.5,5.5,0,4); wall('x',4,-.5,.5,3,4)
    wall('z',-5,-3.5,3.5,0,4); wall('z',5,-3.5,3.5,0,4)
    # подвал стен (приспа) снаружи
    for x0,z0,x1,z1 in ((-5.56,-4.56,5.56,-4.5),(-5.56,4.5,-.5,4.56),(.5,4.5,5.56,4.56),(-5.56,-4.5,-5.5,4.5),(5.5,-4.5,5.56,4.5)):
        box('wall',x0,0,z0,x1,.5,z1,CLAY)
    # дверной косяк и открытая дверь
    for x in (-.62,.5): box('door',x,0,4.5,x+.12,3.1,4.58,BLUE)
    box('door',-.62,3,4.5,.62,3.14,4.58,BLUE)
    for i in range(5): box('door',-1.6+i*.2,.02,4.52,-1.6+i*.2+.19,2.98,4.6,WOOD,.08)
    for y in (.5,2.4): box('door',-1.6,y,4.6,-.6,y+.12,4.63,BLACK)
    for x in (-3,3): window(x,4.5,0,1); window(x,3.5,0,-1)
    for x in (-2,2): window(x,-4.5,0,-1); window(x,-3.5,0,1)
    window(5.5,0,1,0); window(4.5,0,-1,0); window(-5.5,0,-1,0); window(-4.5,0,1,0)
    # потолок и балки
    quad('ceil',(-4.5,3.98,-3.5),(4.5,3.98,-3.5),(4.5,3.98,3.5),(-4.5,3.98,3.5),(170,128,84))
    for x in (-3,0,3): box('ceil',x-.14,3.7,-3.5,x+.14,3.97,3.5,DWOOD)
    # соломенная крыша
    eave,ridge,zr,xr=3.4,7.4,5.35,6.0
    for s in (-1,1):
        for row in range(11):
            t0,t1=row/11,min(1,(row+1.35)/11)
            for i in range(34):
                x0=-xr+2*xr*i/34; x1=x0+2*xr/34
                y0=eave+(ridge-eave)*t0+.05+rnd.uniform(-.05,.05); y1=eave+(ridge-eave)*t1
                z0=s*zr*(1-t0); z1=s*zr*(1-t1); col=shade(STRAW,.18)
                a,b,c,d=(x0,y0,z0),(x1,y0+rnd.uniform(-.04,.04),z0),(x1,y1,z1),(x0,y1,z1)
                if s>0: quad('roof',a,b,c,d,col)
                else: quad('roof',b,a,d,c,col)
        quad('roof',*(((-xr,eave,s*zr),(-xr,ridge,0),(xr,ridge,0),(xr,eave,s*zr)) if s>0 else
                      ((-xr,eave,s*zr),(xr,eave,s*zr),(xr,ridge,0),(-xr,ridge,0))),(150,118,54))
        # изнанка свеса, чтобы снизу крыша не просвечивала
        u=[(-xr,eave-.02,s*zr),(-xr,ridge-.02,0),(xr,ridge-.02,0),(xr,eave-.02,s*zr)]
        quad('roof',*(u[::-1] if s>0 else [u[0],u[3],u[2],u[1]][::-1]),(120,94,44))
    stick('roof',(-xr,7.42,0),(xr,7.42,0),.16,(164,128,58),10)
    for s in (-1,1):
        x=s*5.48
        a,b,c=(x,4,-4.5),(x,4,4.5),(x,7.35,0)
        if s>0: tri('wall',b,a,c,WHITE)
        else: tri('wall',a,b,c,WHITE)
        for z in (-2,-1,0,1,2): box('wall',x-.04,4,z-.06,x+.04,7.25-abs(z)*.7,z+.06,DWOOD)
    box('roof',2.8,5.4,-2.0,3.6,7.9,-1.2,WHITE); box('roof',2.74,7.9,-2.06,3.66,8.08,-1.14,CLAY)
    # печь (клетки x 3..4, z -3..-2)
    box('stove',2.5,0,-3.5,4.5,1.25,-1.5,WHITE); box('stove',2.44,1.25,-3.5,4.5,1.38,-1.44,CLAY)
    box('stove',3.0,1.38,-3.5,4.5,2.1,-2.3,WHITE); box('stove',3.5,2.1,-3.5,4.2,3.98,-2.8,WHITE)
    box('stove',2.47,.35,-2.9,2.52,1.0,-2.1,BLACK,0)
    for y,z,r in ((.45,-2.65,.1),(.5,-2.4,.16),(.44,-2.22,.09)):
        tri('stove',(2.46,y-r,z-r*.7),(2.46,y-r,z+r*.7),(2.46,y+r,z),(240,130,40))
    for x in (2.75,3.25,3.75,4.25):   # роспись
        for k in range(6):
            a=k*np.pi/3; cyl('stove',x+.09*np.cos(a),.62+.09*np.sin(a),-1.49,.07,.045,RED,8)
        cyl('stove',x,.62,-1.47,.07,.04,(240,200,40),8); stick('stove',(x,.25,-1.49),(x,.55,-1.49),.015,GREEN)
    # кровать (x -4, z 1..2)
    box('bed',-4.5,0,.5,-3.5,.34,2.5,DWOOD); box('bed',-4.46,.34,.54,-3.54,.55,2.46,(230,226,214))
    box('bed',-4.48,.5,.52,-3.52,.62,1.7,RED); box('bed',-4.3,.55,1.95,-3.7,.78,2.4,(244,240,232))
    for z in (.75,1.05,1.35): box('bed',-4.48,.62,z,-3.52,.625,z+.08,(240,232,216))
    # стол с миской и бутылью, лавка (x 3..4, z 2)
    box('table',2.5,.86,1.5,4.5,1.0,2.5,WOOD,.06)
    for x in (2.6,4.28):
        for z in (1.6,2.28): box('table',x,0,z,x+.12,.86,z+.12,DWOOD)
    box('table',2.9,1.0,1.65,4.1,1.012,2.35,(240,236,224)); box('table',2.9,1.012,1.9,4.1,1.016,2.1,RED)
    cyl('table',3.1,1.02,2.0,.14,.17,CLAY); cyl('table',3.9,1.02,2.05,.42,.12,GLASS,14,.15); cyl('table',3.9,1.44,2.05,.16,.045,GLASS)
    for x,z in ((3.5,1.75),(3.42,2.2)): cyl('table',x,1.02,z,.16,.06,(220,230,230),10)
    box('table',2.6,.45,2.9,4.4,.55,3.35,WOOD,.06)
    for x in (2.7,4.2): box('table',x,0,2.95,x+.1,.45,3.3,DWOOD)
    # половик, рушники, связки лука
    for i in range(14):
        z=-1.2+i*.2; quad('rug',(-1.4,.02,z+.19),(1.4,.02,z+.19),(1.4,.02,z),(-1.4,.02,z),(RED,(232,222,196),(44,70,130))[i%3])
    for x in (-1.2,.9):
        box('rug',x,2.0,-3.5,x+.3,2.9,-3.46,(240,236,228))
        for y in (2.1,2.25): box('rug',x,y,-3.47,x+.3,y+.07,-3.44,RED)
    for x,z in ((-4.3,-.9),(4.3,.9),(1.4,-3.3)):
        stick('rug',(x,3.9,z),(x,2.7,z),.012,STRAW)
        for k in range(8): cyl('rug',x+rnd.uniform(-.09,.09),2.75+k*.13,z+rnd.uniform(-.09,.09),.15,.07,(196,130,60),8,.4)
    # крышка погреба стоит открытой
    for i in range(5): box('hatch',-4.5+i*.2,.02,-2.5,-4.5+i*.2+.19,.98,-2.42,WOOD,.1)
    box('hatch',-4.5,.75,-2.42,-3.5,.85,-2.39,BLACK)

def build_cellar():
    """полки с банками, бочки, колбасы; пол погреба на y=0, комната x -4.5..2.5, z -3.5..1.5"""
    for y in (.7,1.45,2.2):
        box('shelf',-2.6,y,-3.5,2.5,y+.08,-2.95,WOOD,.08)
        x=-2.45
        while x<2.3:
            kind=rnd.integers(3)
            col=((126,150,62),(150,40,50),(200,120,40))[kind]
            cyl('shelf',x+.14,y+.08,-3.2,.36,.14,col,10,.06); cyl('shelf',x+.14,y+.44,-3.2,.07,.10,((200,200,204),RED)[rnd.integers(2)],10)
            x+=.36
    for x in (-2.66,2.42): box('shelf',x,0,-3.5,x+.12,2.6,-2.95,DWOOD)
    for x,z in ((1.9,.9),(1.9,-.3),(.8,.95)):
        cyl('barrel',x,0,z,1.05,.42,WOOD,18,.16)
        for y in (.12,.5,.88): cyl('barrel',x,y,z,.07,.42*(1+.16*np.sin(np.pi*(y+.03)/1.05))+.012,BLACK,18)
    for x,z in ((-3.9,1.0),(-3.2,1.1)):
        cyl('sack',x,0,z,.7,.28,(186,160,112),12,.3); cyl('sack',x,.68,z,.16,.1,(170,144,100),8)
    stick('meat',(-3.4,2.85,-.6),(2.0,2.85,-.6),.05,DWOOD)
    for i,x in enumerate(np.linspace(-3.0,1.6,9)):
        stick('meat',(x,2.85,-.6),(x,2.5,-.6),.01,STRAW)
        if i%3==2: base['tube']('meat',[(x,2.5,-.6,.05),(x,2.3,-.6,.2),(x,2.05,-.6,.17),(x,1.9,-.6,.03)],(168,86,64),12,4)
        else: base['tube']('meat',[(x-.14,2.48,-.6,.06),(x-.16,2.05,-.6,.075),(x,1.86,-.6,.075),(x+.16,2.05,-.6,.075),(x+.14,2.48,-.6,.06)],(132,50,38),10,4)

def build_pigsty():
    """загон: столбы на клетках |x|=7 и |z|=6, калитка x 0..1 спереди, солома в середине"""
    def run(a,b):
        a=np.array(a,float); b=np.array(b,float); n=int(round(np.linalg.norm(b-a)/1.0))
        for i in range(n+1):
            x,z=a+(b-a)*i/n
            box('fence',x-.11,0,z-.11,x+.11,1.75+rnd.uniform(-.05,.08),z+.11,DWOOD,.1)
        d=(b-a)/np.linalg.norm(b-a); w=np.array((abs(d[1]),abs(d[0])))*.05
        for y in (.3,.8,1.3):
            for i in range(n):
                p=a+(b-a)*i/n; q=a+(b-a)*(i+1)/n
                box('fence',min(p[0],q[0])-w[0],y+rnd.uniform(-.03,.03),min(p[1],q[1])-w[1],max(p[0],q[0])+w[0],y+.24,max(p[1],q[1])+w[1],WOOD,.14)
    run((-7,-6),(7,-6)); run((-7,-6),(-7,6)); run((7,-6),(7,6)); run((-7,6),(-.5,6)); run((1.5,6),(7,6))
    # соломенная подстилка
    n=40
    for i in range(n):
        t0,t1=i/n*2*np.pi,(i+1)/n*2*np.pi
        tri('straw',(0,.16,0),(2.9*np.sin(t0),.02,3.8*np.cos(t0)),(2.9*np.sin(t1),.02,3.8*np.cos(t1)),shade((188,150,66),.08))
    for i in range(1400):
        a=rnd.uniform(0,2*np.pi); r=rnd.uniform(0,1)**.5*1.1
        x,z=2.9*r*np.sin(a),3.8*r*np.cos(a); y=.04+.13*max(0,1-r)+rnd.uniform(0,.07)
        b=rnd.uniform(0,np.pi); L=rnd.uniform(.18,.42)
        dx,dz=np.cos(b)*L,np.sin(b)*L; w=.018
        col=shade((222,184,90),.2); y1=y+rnd.uniform(-.02,.09)
        quad('straw',(x,y,z),(x+dx,y1,z+dz),(x+dx-dz/L*w,y1,z+dz+dx/L*w),(x-dz/L*w,y,z+dx/L*w),col)
        quad('straw',(x-dz/L*w,y,z+dx/L*w),(x+dx-dz/L*w,y1,z+dz+dx/L*w),(x+dx,y1,z+dz),(x,y,z),col)
    # корыто у задней стенки и ведро
    box('trough',-2.2,0,-5.35,2.2,.18,-4.55,DWOOD)
    for z0,z1 in ((-5.35,-5.23),(-4.67,-4.55)): box('trough',-2.2,.18,z0,2.2,.55,z1,WOOD,.1)
    for x in (-2.2,2.08): box('trough',x,.18,-5.23,x+.12,.55,-4.67,WOOD,.1)
    quad('trough',(-2.08,.42,-4.67),(2.08,.42,-4.67),(2.08,.42,-5.23),(-2.08,.42,-5.23),(150,116,66))
    cyl('trough',3.2,0,-5.0,.55,.3,(140,146,152),14,.05)

# ---- Свинота ----
def standing_height():
    parts.clear(); sv['build_whole']()
    return max(v[1] for fs in parts.values() for a,b,c,_ in fs for v in (a,b,c))
SCALE=3.0/standing_height()
def lie(part,v):
    v=v.copy()
    if part.startswith('leg'):
        front=part[4]=='f'; piv=np.array((v[0],.55 if front else .62,.38 if front else -.70))
        t=np.radians(-80 if front else -84); d=v-piv
        v=piv+np.array((0,d[1]*np.cos(t)-d[2]*np.sin(t),d[1]*np.sin(t)+d[2]*np.cos(t)))
        v[0]+=np.sign(v[0])*(.03 if front else .10)
    else:
        w=np.clip((v[2]-.40)/.55,0,1); t=np.radians(13)*w; piv=np.array((0,.92,.50)); d=v-piv
        v=piv+np.array((d[0],d[1]*np.cos(t)-d[2]*np.sin(t),d[1]*np.sin(t)+d[2]*np.cos(t)))
    v[1]-=.29
    v*=SCALE
    v[1]=max(v[1]+.10,.06)
    return v
def build_svinota_lying():
    sv['build_whole']()
    for p in list(parts): parts[p]=[(lie(p,a),lie(p,b),lie(p,c),col) for a,b,c,col in parts[p]]

def save(name,build):
    parts.clear(); build()
    with open(A+name+'.tris','w') as f:
        for part,fs in parts.items():
            for a,b,c,col in fs:
                f.write(part+' '+' '.join('%.3f'%v for v in (*a,*b,*c))+' %02x%02x%02x\n'%col)
    print(name,sum(map(len,parts.values())))

if __name__=="__main__":
    from PIL import Image, ImageDraw, ImageFont
    save('house',build_house); save('cellar',build_cellar); save('pigsty',build_pigsty); save('svinota_lying',build_svinota_lying)
    print('scale',SCALE)
    def scene():
        build_pigsty(); st=dict(parts); parts.clear(); build_svinota_lying()
        for k,v in st.items(): parts[k+'_s']=v
    def inside():
        build_house()
        for k in ('roof','ceil','wall','window','door'): parts.pop(k,None)
    out=Image.new('RGB',(1800,1800),(52,58,66)); d=ImageDraw.Draw(out)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
    for fn,yaw,pitch,x,y,label in ((build_house,-.55,.25,0,0,'Хата'),(inside,-.35,.85,900,0,'Внутри'),
                                   (scene,-.6,.6,0,900,'Свинарник'),(build_cellar,-.25,.25,900,900,'Погреб (декор)')):
        im,_=shot(fn,900,yaw,pitch); out.paste(im,(x,y)); d.text((x+450,y+860),label,fill=(240,240,240),font=font,anchor='mm')
    out.save('/home/claude/model/home_preview.png')
