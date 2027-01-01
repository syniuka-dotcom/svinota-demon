"""Low-poly NPC: Дискетыч, Кабанчик, Тракторист и синий трактор."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
items_src = open('tools/items.py').read()
exec(items_src[:items_src.index('def build_mangal(')])
exec(items_src[items_src.index('def shot('):items_src.index('def export(')])
WHITE=(244,244,240); BLACK=(24,22,22); NAVY=(52,58,120); SILVER=(186,192,200); LABEL=(236,232,214)
TEAR=(80,170,240); BOAR=(110,74,52); BOARD=(76,50,38); SNOUT=(196,128,118); TUSK=(238,230,200)
BLUE=(36,92,190); BLUED=(24,62,134); TIRE=(34,34,36); RIM=(208,208,200); SKIN=(214,160,122)
PLAID=(160,48,44); JEANS=(60,80,116); STRAW=(218,184,96); HAIR=(120,80,40); GLASS=(170,212,224)

def disc(p,x,y,z,rx,ry,col,n=18,d=.012):
    ring=[np.array((x+rx*np.cos(t),y+ry*np.sin(t),z)) for t in np.arange(n)/n*2*np.pi]
    skin(p,[[v-(0,0,d) for v in ring],ring],col)
def line(p,pts,r,col,n=8): tube(p,[(*q,r) for q in pts],col,n,3)

JIT_SRC=open('tools/kumasik.py').read()
exec(JIT_SRC[JIT_SRC.index('def jit(v):'):JIT_SRC.index('for p in parts: parts[p]=[(jit')])
def roughen():
    for p in parts: parts[p]=[(jit(a),jit(b),jit(c),col) for a,b,c,col in parts[p]]

def slab(p,cx,cy,w,h,z0,z1,col,r=.05,step=.07):
    """пластина со скруглёнными углами, поверхность разбита на много треугольников"""
    out=[]
    for sx,sy,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for t in np.radians(a0+np.linspace(0,90,7)):
            out.append((cx+sx*(w/2-r)+r*np.cos(t), cy+sy*(h/2-r)+r*np.sin(t)))
    out=np.array(out); mid=np.array((cx,cy))
    def ring(k,z): return [np.array((*(mid+(q-mid)*k),z)) for q in out]
    ob=.018
    V=[ring(0.001,z0),ring(.5,z0),ring(.96,z0),ring(1,z0+ob),ring(1,z1-ob),ring(.96,z1),ring(.75,z1),ring(.5,z1),ring(.25,z1),ring(.001,z1)]
    skin(p,V,col,False)

def build_disketych(cry=False):
    body=(48,58,140); dark=(30,36,92); lid=(238,188,156) if False else (44,52,128)
    slab('d',0,.52,.96,.98,-.09,.09,body,.07)
    # металлическая шторка с окошком
    slab('d',-.04,.875,.54,.26,.075,.115,SILVER,.02); slab('d',.09,.875,.12,.19,.108,.122,dark,.02)
    for y in (.80,.95): slab('d',-.16,y,.16,.012,.108,.12,(140,148,160),.004)
    # этикетка с линейками
    slab('d',0,.36,.78,.58,.08,.104,LABEL,.035); slab('d',0,.615,.78,.07,.09,.110,(196,52,52),.02)
    for y in (.11,.16): slab('d',0,y,.64,.007,.10,.108,(150,160,190),.002)
    for s in (-1,1):
        slab('d',s*.42,.09,.055,.055,.08,.105,BLACK,.01)
        x=s*.17
        disc('d',x,.48,.118,.115,.125,BLACK,22); disc('d',x,.48,.126,.102,.112,WHITE,22)
        py=.445 if cry else .478
        disc('d',x-s*.012,py,.136,.058,.064,(60,130,190),18); disc('d',x-s*.012,py,.146,.032,.036,BLACK,14)
        disc('d',x-s*.012+.022,py+.026,.156,.017,.017,WHITE,10); disc('d',x-s*.012-.018,py-.022,.156,.008,.008,WHITE,8)
        lid_y=.575 if cry else .595
        line('d',[(x-.11,.52,.14),(x-.06,lid_y-.005,.155),(x+.06,lid_y-.005,.155),(x+.11,.52,.14)],.013,dark)
        if cry: brow=[(x-.10,.635+(0 if s<0 else .075),.13),(x,.685,.14),(x+.10,.635+(.075 if s<0 else 0),.13)]
        else: brow=[(x-.10,.65,.13),(x,.69+(s>0)*.05,.14),(x+.10,.655+(s>0)*.035,.13)]
        line('d',brow,.022,BLACK)
        disc('d',s*.29,.31,.112,.06,.035,(232,150,140),14)
    if cry:
        disc('d',0,.235,.115,.125,.095,BLACK,22); disc('d',0,.195,.128,.075,.042,(200,80,90),18); disc('d',0,.305,.130,.085,.016,WHITE,14)
        for s in (-1,1):
            tube('d',[(s*.18,.385,.15,.018),(s*.23,.31,.165,.034),(s*.27,.19,.17,.030),(s*.29,.07,.165,.045),(s*.295,.02,.16,.004)],TEAR,10,4)
            for x,y,r in ((s*.44,.50,.032),(s*.52,.33,.024),(s*.36,.14,.022)):
                tube('d',[(x,y-r,.17,.004),(x,y-r*.3,.17,r),(x,y+r*.6,.17,r*.6),(x,y+r*2.2,.17,.002)],TEAR,10,3)
    else:
        line('d',[(-.15,.26,.118),(-.08,.195,.128),(.04,.18,.13),(.12,.22,.128),(.18,.295,.118)],.019,BLACK)
        line('d',[(.165,.31,.118),(.20,.285,.118)],.011,BLACK)

def build_boar():
    back=[(0,.37,-.42,.04),(0,.39,-.35,.19),(0,.40,-.18,.275),(0,.42,0,.285),(0,.45,.16,.30),(0,.46,.28,.24)]
    front=[(0,.47,.22,.22),(0,.48,.36,.22),(0,.45,.47,.17),(0,.41,.57,.12),(0,.39,.68,.085)]
    tube('b',back,BOAR,24,6); tube('b',front,BOAR,22,6)
    # шерсть: тысячи тонких клиньев, уложенных назад
    tones=[(132,90,60),(104,70,48),(80,54,38),(58,40,30),(150,112,78)]
    for a,b,c,_ in list(parts['b']):
        a,b,c=map(np.array,(a,b,c)); n=np.cross(b-a,c-a); area=np.linalg.norm(n)/2
        if area<1e-7: continue
        n/=2*area
        for _k in range(rng.poisson(area*2600)):
            u,v=rng.random(2)
            if u+v>1: u,v=1-u,1-v
            q=a+(b-a)*u+(c-a)*v
            if q[2]>.58: continue
            d=np.array((0,-.25,-1.))+n*.75+rng.normal(0,.2,3); d/=np.linalg.norm(d)
            side=np.cross(d,n); side/=np.linalg.norm(side)+1e-9
            ln=rng.uniform(.05,.10)*(1.5 if q[1]>.62 else 1)
            col=tones[3] if q[1]>.64 else tones[rng.integers(0,5)]
            tri('b',q-side*.009,q+side*.009,q+d*ln,col)
    tube('b',[(0,.39,.665,.092),(0,.39,.715,.10),(0,.39,.74,.092)],SNOUT,20,3)
    for s in (-1,1):
        disc('b',s*.036,.388,.748,.020,.030,(90,48,44),12)
        tube('b',[(s*.105,.53,.505,.022),(s*.11,.53,.55,.040),(s*.11,.53,.575,.022)],BLACK,12,3)
        disc('b',s*.11+.012,.545,.583,.010,.010,WHITE,8)
        line('b',[(s*.065,.575,.565),(s*.115,.592,.565),(s*.165,.565,.535)],.017,BOARD)
        tube('b',[(s*.075,.345,.62,.022),(s*.125,.345,.675,.018),(s*.145,.40,.70,.011),(s*.135,.455,.69,.002)],TUSK,10,4)
        tube('b',[(s*.115,.62,.39,.065),(s*.165,.71,.37,.062),(s*.20,.79,.37,.030),(s*.215,.835,.38,.003)],BOARD,12,4)
        tube('b',[(s*.135,.65,.425,.026),(s*.175,.73,.405,.026),(s*.20,.79,.395,.004)],(176,116,104),8,3)
        for z in (-.24,.17):
            tube('b',[(s*.16,.34,z,.10),(s*.175,.21,z-.005,.07),(s*.18,.13,z+.015,.048),(s*.18,.05,z+.01,.055)],(82,56,40),16,4)
            for t in (-1,1): tube('b',[(s*.18+t*.027,.065,z+.015,.033),(s*.18+t*.032,0,z+.035,.036)],TIRE,10,2)
    for i,z in enumerate(np.linspace(-.30,.40,60)):
        y=.665+.05*np.sin(i/59*3.14); x=rng.uniform(-.035,.035)
        tube('b',[(x,y,z,.018),(x*1.6,y+rng.uniform(.07,.14),z-.07,.002)],tones[3],4,1)
    line('b',[(0,.43,-.41),(0,.50,-.48),(0,.565,-.45),(0,.54,-.40),(0,.505,-.43)],.017,(150,100,80),8)
    for i in range(14): tube('b',[(0,.51,-.43,.012),(rng.uniform(-.06,.06),.51+rng.uniform(-.07,.03),-.50,.001)],tones[3],4,1)
    roughen()

def build_driver():
    """тот же уровень детализации, что у Кумасика, другая одежда и лицо"""
    k=open('tools/kumasik.py').read(); k=k[:k.index('def render(')]
    k=k.replace('SHIRT=(236,232,218)','SHIRT=(166,50,44)').replace('PANTS=(100,68,44)','PANTS=(62,86,128)').replace('BOOT=(42,52,44)','BOOT=(92,62,40)')
    k=k.replace('RED=(176,36,36)','RED=(130,36,34)').replace('HAIR=(70,45,30)','HAIR=(150,96,48)').replace('SKIN=(214,160,122)','SKIN=(208,146,110)')
    a=k.index('# вышивка и воротник'); b=k.index('# руки: плечо')
    overalls="""# комбинезон
DEN=PANTS; DEN2=(46,64,100)
def over_z(x,y): return (chest(x,y) if y>.90 else chest(x,.90))+.014
def half(y): return float(np.interp(y,[.86,1.05,1.24],[.20,.18,.14]))
G=[[np.array((u*half(y),y,over_z(u*half(y),y))) for u in np.linspace(-1,1,11)] for y in np.linspace(.86,1.24,10)]
for A,B in zip(G,G[1:]):
    for i in range(10): quad('body',A[i],A[i+1],B[i+1],B[i],DEN)
ringsoft('body',[(.80,.228,.168,0,0),(.90,.25,.196,0,.018),(.965,.254,.20,0,.022)],DEN,20,3,False)
def patch(x,y,w,h,col,off):
    quad('body',*[(px,py,over_z(px,py)+off) for px,py in ((x-w,y-h),(x+w,y-h),(x+w,y+h),(x-w,y+h))],col)
patch(0,1.12,.085,.065,DEN2,.006); patch(0,1.18,.085,.005,(220,190,110),.010)
for s in (-1,1):
    path=[(s*.115,y) for y in np.linspace(1.23,1.47,8)]
    for (x1,y1),(x2,y2) in zip(path,path[1:]):
        quad('body',(x1-.022,y1,chest(x1,y1)+.016),(x1+.022,y1,chest(x1,y1)+.016),(x2+.022,y2,chest(x2,y2)+.016),(x2-.022,y2,chest(x2,y2)+.016),DEN)
    patch(s*.115,1.22,.020,.020,(222,180,70),.020)
    front('body',(s*.004,1.485,.115),(s*.095,1.515,.10),(s*.055,1.445,.145),RED)
for y in (1.05,1.32,1.40):
    for s in (-1,1): patch(s*.225,y,.035,.008,(40,30,30),.004)
"""
    k=k[:a]+overalls+k[b:]
    a=k.index("    tube('head',[(0,1.618,.195,.022)"); b=k.index('# нос')
    k=k[:a]+k[b:]
    a=k.index("decal([(-.042,1.578)"); b=k.index('# лёгкая неровность') if '# лёгкая неровность' in k[a:] else len(k)
    face_hat="""decal([(-.085,1.602),(-.04,1.567),(.04,1.567),(.085,1.602),(.03,1.592),(-.03,1.592)],(70,24,24),.008)
decal([(-.06,1.596),(-.03,1.582),(.03,1.582),(.06,1.596)],WHITE,.012)
for i in range(260):
    x=rng.uniform(-.13,.13); y=rng.uniform(1.525,1.63)
    if abs(x)<.095 and 1.56<y<1.61: continue
    decal([(x-.004,y),(x,y-.004),(x+.004,y),(x,y+.004)],(120,86,70),.004)
ringsoft('head',[(1.66,.11,.07,0,-.12),(1.72,.175,.11,0,-.085),(1.79,.183,.15,0,-.04),(1.83,.18,.18,0,-.01)],HAIR,18,2,False)
STRAW=(220,186,100); STRAW2=(190,152,72)
ringsoft('head',[(1.815,.30,.31,0,0),(1.825,.345,.355,0,0),(1.84,.34,.35,0,0),(1.838,.19,.197,0,0)],STRAW,32,3,False)
ringsoft('head',[(1.835,.192,.198,0,0),(1.90,.182,.188,0,0),(1.965,.15,.155,0,0),(1.985,.09,.095,0,0),(1.975,.02,.02,0,0)],STRAW,28,3)
ringsoft('head',[(1.842,.197,.204,0,0),(1.895,.190,.196,0,0)],(36,92,190),28,2,False)
for t in np.linspace(0,2*np.pi,90,endpoint=False):
    r=.345; q=np.array((r*np.sin(t),1.832,r*1.03*np.cos(t)))
    tri('head',q,q+(.012*np.cos(t),0,-.012*np.sin(t)),q*(1.10,1,1.10)+(0,rng.uniform(-.015,.01),0),STRAW2)
for p_ in parts: parts[p_]=[(a_,b_,c_,col) for a_,b_,c_,col in parts[p_]]
"""
    tail=k[a:]; j=tail.index('def jit(v):')
    k=k[:a]+face_hat+tail[j:]
    env={}; exec(k,env)
    for name,v in env['parts'].items(): parts.setdefault(name,[]).extend(v)

def wheel(x,y,z,r,w,part):
    for rr,ww,col in ((r,w,TIRE),(r*.58,w+.03,RIM),(r*.22,w+.06,BLUE)):
        tube(part,[(x-ww/2,y,z,rr),(x+ww/2,y,z,rr)],col,22,1)
    for t in np.arange(16)/16*2*np.pi:
        tube(part,[(x-w/2,y+r*np.sin(t),z+r*np.cos(t),.028),(x+w/2,y+r*np.sin(t+.12),z+r*np.cos(t+.12),.028)],TIRE,5,1)

def build_tractor():
    for s in (-1,1):
        wheel(s*.72,.62,-.55,.60,.32,'wheel_rear'); wheel(s*.55,.34,.85,.32,.22,'wheel_front')
        box('w',(s*.62,1.28,-.55),(.46,.09,.80),BLUE)
    box('w',(0,.60,.05),(.62,.34,2.0),BLUED); box('w',(0,.96,.62),(.66,.44,1.02),BLUE)
    box('w',(0,.96,1.14),(.56,.34,.04),TIRE)
    for y in (.86,.94,1.02,1.10): box('w',(0,y,1.167),(.50,.022,.012),SILVER)
    for s in (-1,1):
        disc('w',s*.25,1.14,1.18,.055,.055,(255,226,120),12,.06)
        for z in (-.95,-.10): tube('w',[(s*.46,.90,z,.035),(s*.46,2.20,z,.035)],BLUED,8,1)
    box('w',(0,.94,-.55),(.90,.20,.90),BLUE); box('w',(0,2.24,-.52),(1.10,.10,1.08),BLUE)
    box('w',(0,1.16,-.75),(.42,.12,.40),TIRE); box('w',(0,1.42,-.94),(.42,.44,.10),TIRE)
    tube('w',[(.22,1.16,.35,.055),(.22,1.95,.35,.055)],TIRE,12,1); tube('w',[(.22,1.95,.35,.07),(.22,2.02,.35,.07)],METAL,12,1)
    tube('w',[(0,1.10,.08,.025),(0,1.42,-.18,.025)],TIRE,8,1)
    ring=[(.19*np.cos(t),1.42+.12*np.sin(t),-.18-.14*np.sin(t),.025) for t in np.linspace(0,2*np.pi,17)]
    tube('w',ring,TIRE,8,1,False)

if __name__=="__main__":
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',36)
    items=(('Дискетыч',lambda:build_disketych(),-.25,.12),('Дискетыч плачет',lambda:build_disketych(True),-.25,.12),('Кабанчик',build_boar,-.75,.22),
           ('Тракторист',build_driver,-.35,.10),('Трактор',build_tractor,-.75,.25))
    out=Image.new('RGB',(1800,1320),(52,58,66)); d=ImageDraw.Draw(out)
    for i,(name,fn,yaw,pitch) in enumerate(items):
        im,n=shot(fn,600,yaw,pitch); x,y=(i%3)*600+(300 if i>2 else 0),(i//3)*660
        out.paste(im,(x,y)); d.text((x+300,y+625),name,fill=(240,240,240),font=font,anchor='mm'); print(name,n)
    out.save('/home/claude/model/npcs_preview.png')
