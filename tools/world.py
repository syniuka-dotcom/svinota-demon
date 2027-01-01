"""Остановка (3D), шампур (3D-предмет), пшеница. Запуск из корня проекта."""
import json, numpy as np
from PIL import Image, ImageDraw
g={'__name__':'npcs'}; exec(open('tools/npcs.py').read(),g)
exec("""
CONC=(178,176,166); CONC2=(140,138,130); ROOF=(150,64,44); WOOD=(150,100,56); IRON=(52,56,60); BLUE=(36,92,190)
SUN=(240,188,40); SKY=(84,150,200); GRASSC=(86,140,60); RED=(180,48,40); WHITE=(236,234,224); GREEN=(52,104,70)

def build_stop():
    # пол, задняя и боковые стены
    box('s',(0,.04,-.15),(5.6,.08,2.3),CONC2)
    for i,x in enumerate(np.linspace(-2.55,2.55,18)):
        for j,y in enumerate(np.linspace(.23,2.75,9)):
            box('s',(x,y,-1.15),(.296,.31,.16),CONC if (i*7+j*3)%5 else (168,164,154))
    for s in (-1,1):
        for j,y in enumerate(np.linspace(.23,2.75,9)):
            for k,z in enumerate(np.linspace(-.93,.0,4)):
                if 1.2<y<2.1 and k in (1,2): continue
                box('s',(s*2.62,y,z),(.16,.31,.30),CONC if (j+k)%3 else CONC2)
        tube('s',[(s*2.62,0,.72,.06),(s*2.62,2.9,.72,.06)],BLUE,12,1)
    # мозаика: небо, солнце, поле
    def tile(x,y,col):
        v=lambda: rng.uniform(-.012,.012)
        a=(x-.065+v(),y-.065+v(),-1.06); b=(x+.065+v(),y-.065+v(),-1.06); c=(x+.065+v(),y+.065+v(),-1.06); d=(x-.065+v(),y+.065+v(),-1.06)
        k=rng.uniform(.86,1.12); col=tuple(int(min(255,q*k)) for q in col)
        tri('s',a,b,c,col); tri('s',a,c,d,col)
    for x in np.arange(-2.1,2.11,.14):
        for y in np.arange(.95,2.55,.14):
            dx,dy=x-.9,y-2.05; r=np.hypot(dx,dy); field=1.45+.15*np.sin(x*2.2)
            if r<.28: col=SUN
            elif r<.52 and int((np.arctan2(dy,dx)+7)*4)%2==0: col=(244,140,40)
            elif y<field: col=(226,180,60) if int((x+y)*3.5)%2 else GRASSC
            else: col=SKY
            tile(x,y,col)
    # крыша с наклоном
    for i,x in enumerate(np.linspace(-2.85,2.85,24)):
        col=ROOF if i%2 else (168,76,52)
        a=np.array((x-.12,3.10,-1.45)); b=np.array((x+.12,3.10,-1.45)); c=np.array((x+.12,2.86,1.05)); d=np.array((x-.12,2.86,1.05))
        h=np.array((0,.07 if i%2 else .045,0))
        for p in ((a+h,d+h,c+h,b+h),(a,b,c,d),(d,c,c+h,d+h),(a,a+h,b+h,b)):
            tri('s',p[0],p[1],p[2],col); tri('s',p[0],p[2],p[3],col)
    box('s',(0,2.86,.98),(5.7,.10,.08),IRON)
    # лавочка
    for z in (-.80,-.64,-.48): box('s',(0,.52,z),(3.4,.07,.13),WOOD)
    for y in (.80,.98): box('s',(0,y,-.95),(3.4,.13,.05),(166,112,62))
    for x in (-1.6,0,1.6):
        tube('s',[(x,0,-.45,.04),(x,.50,-.45,.04)],IRON,8,1); tube('s',[(x,0,-.9,.04),(x,1.05,-.95,.04)],IRON,8,1)
    # знак остановки
    tube('s',[(3.35,0,.7,.05),(3.35,2.4,.7,.05)],(190,190,186),12,1)
    box('s',(3.35,2.62,.7),(.70,.70,.06),BLUE); box('s',(3.35,2.62,.736),(.56,.56,.012),WHITE)
    for pts in ([(3.35,2.84),(3.16,2.40)],[(3.35,2.84),(3.54,2.40)],[(3.245,2.55),(3.455,2.55)]):
        tube('s',[(pts[0][0],pts[0][1],.75,.028),(pts[1][0],pts[1][1],.75,.028)],IRON,8,1)
    # урна и объявления
    ringsoft('s',[(0,.20,.20,-3.15,.4),(.65,.26,.26,-3.15,.4)],GREEN,16,2,False)
    ringsoft('s',[(.65,.28,.28,-3.15,.4),(.70,.28,.28,-3.15,.4)],IRON,16,1,False)
    for x,y,col in ((-2.3,1.55,WHITE),(-2.22,1.18,(236,220,140))):
        box('s',(x,y,-1.04),(.28,.34,.01),col)
        for k in range(4): box('s',(x,y+.09-k*.06,-1.03),(.20,.014,.006),IRON)
""",g)
exec("""
def build_skewer():
    pass
""",g)
A='src/main/resources/assets/svinotademon/'
g['parts'].clear(); g['build_stop']()
with open(A+'models/bus_stop.tris','w') as f:
    for part,fs in g['parts'].items():
        for a,b,c,col in fs: f.write(part+' '+' '.join('%.4f'%v for v in (*a,*b,*c))+' %02x%02x%02x\n'%col)
im,n=g['shot'](g['build_stop'],1000,-.4,.17); im.save('/home/claude/model/stop_preview.png'); print('stop',n)

# ---- шампур: 3D-модель предмета из элементов ----
COLORS={'wood':(132,84,44),'wood2':(104,64,34),'brass':(208,164,70),'steel':(188,196,204),'edge':(236,240,244)}
pal=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(pal); uv={}
for i,(k,c) in enumerate(COLORS.items()):
    d.rectangle((i*3,0,i*3+2,2),fill=c+(255,)); uv[k]=[i*3+.5,.5,i*3+2.5,2.5]
pal.save(A+'textures/item/shampur.png')
els=[]
def el(x0,y0,z0,x1,y1,z1,k,turn=0):
    e={"from":[x0,y0,z0],"to":[x1,y1,z1],"faces":{f:{"uv":uv[k],"texture":"#p"} for f in ('north','south','east','west','up','down')}}
    if turn: e["rotation"]={"origin":[8,(y0+y1)/2,8],"axis":"y","angle":turn}
    els.append(e)
# проволочное кольцо вместо рукояти
for x0,y0,x1,y1 in ((7,-15.6,9,-15),(6,-15,7,-14.4),(9,-15,10,-14.4),(5.4,-14.4,6,-11.6),(10,-14.4,10.6,-11.6),
                    (6,-11.6,7,-11),(9,-11.6,10,-11),(7,-11,9,-10.4)):
    el(x0,y0,7.7,x1,y1,8.3,'steel')
el(7.6,-10.4,7.7,8.4,-8,8.3,'steel')
# витая шейка
for i in range(12):
    el(7.25,-8+i*.9,7.8,8.75,-8+(i+1)*.9,8.2,'edge' if i%2 else 'steel',(0,45,0,-45)[i%4])
# длинный тонкий плоский прут и скошенное остриё
el(7.45,2.8,7.8,8.55,28,8.2,'steel'); el(7.85,2.8,7.77,8.15,28,8.23,'edge')
el(7.45,28,7.8,8.25,29.4,8.2,'steel'); el(7.45,29.4,7.82,7.95,30.8,8.18,'edge'); el(7.45,30.8,7.85,7.7,32,8.15,'edge')
def disp(third,first,thirdT,firstT):
    t={"rotation":third,"translation":thirdT,"scale":[.9,.9,.9]}; f={"rotation":first,"translation":firstT,"scale":[.8,.8,.8]}
    return {"thirdperson_righthand":t,"thirdperson_lefthand":t,"firstperson_righthand":f,"firstperson_lefthand":f,
            "gui":{"rotation":[0,0,-45],"translation":[0,0,0],"scale":[.46,.46,.46]},
            "ground":{"rotation":[0,0,90],"translation":[0,2,0],"scale":[.6,.6,.6]},
            "fixed":{"rotation":[0,0,-45],"scale":[.5,.5,.5]}}
model={"textures":{"p":"svinotademon:item/shampur","particle":"svinotademon:item/shampur"},"gui_light":"front","elements":els,
       "display":disp([-60,0,0],[-20,0,8],[0,3,-6.5],[0,6.5,-3])}
json.dump(model,open(A+'models/item/shampur.json','w'))
# выставленный вперёд, как копьё
json.dump({"parent":"svinotademon:item/shampur","display":disp([0,0,0],[-85,0,0],[0,7.5,1.5],[-1,-0.5,-7])},open(A+'models/item/shampur_braced.json','w'))
json.dump({"model":{"type":"minecraft:condition","property":"minecraft:using_item",
  "on_true":{"type":"minecraft:model","model":"svinotademon:item/shampur_braced"},
  "on_false":{"type":"minecraft:model","model":"svinotademon:item/shampur"}}},open(A+'items/shampur.json','w'))

# ---- высокая пшеница ----
r=np.random.default_rng(3)
tall=Image.new('RGBA',(16,32),(0,0,0,0)); d=ImageDraw.Draw(tall)
for x in (1,3,5,8,10,12,14):
    top=int(r.integers(1,8)); lean=int(r.integers(-1,2))
    d.line((x,31,x+lean,top+6),fill=(188,150,60,255))
    d.line((x,31,x,22),fill=(142,140,52,255))
    for k in range(7):
        y=top+k
        d.point((x+lean,y),fill=(232,196,80,255))
        d.point((x+lean+(1 if k%2 else -1),y),fill=(206,164,60,255))
    d.line((x+lean,top,x+lean,max(0,top-2)),fill=(244,220,130,255))
tall.crop((0,0,16,16)).save(A+'textures/block/tall_wheat_top.png'); tall.crop((0,16,16,32)).save(A+'textures/block/tall_wheat_bottom.png')
for half in ('top','bottom'):
    json.dump({"parent":"minecraft:block/cross","textures":{"cross":f"svinotademon:block/tall_wheat_{half}"}},open(A+f'models/block/tall_wheat_{half}.json','w'))
json.dump({"variants":{"half=lower":{"model":"svinotademon:block/tall_wheat_bottom"},"half=upper":{"model":"svinotademon:block/tall_wheat_top"}}},open(A+'blockstates/tall_wheat.json','w'))
json.dump({"model":{"type":"minecraft:model","model":"svinotademon:item/tall_wheat"}},open(A+'items/tall_wheat.json','w'))
json.dump({"parent":"minecraft:item/generated","textures":{"layer0":"svinotademon:block/tall_wheat_top"}},open(A+'models/item/tall_wheat.json','w'))

# ---- данные мира ----
D='src/main/resources/data/svinotademon/'
b=json.load(open('/home/claude/ref/mc/data/minecraft/worldgen/biome/plains.json'))
b['temperature']=0.9
b['features'][9]=['minecraft:glow_lichen','svinotademon:tall_wheat','minecraft:patch_grass_plain','minecraft:patch_sugar_cane']
b['spawners']['creature']=[{"type":"minecraft:chicken","maxCount":4,"minCount":2,"weight":10},{"type":"minecraft:cow","maxCount":3,"minCount":2,"weight":6}]
json.dump(b,open(D+'worldgen/biome/fields.json','w'),indent=2)
json.dump({"type":"minecraft:simple_block","config":{"to_place":{"type":"minecraft:simple_state_provider","state":{"Name":"svinotademon:tall_wheat","Properties":{"half":"lower"}}}}},open(D+'worldgen/configured_feature/tall_wheat.json','w'))
p=json.load(open('/home/claude/ref/mc/data/minecraft/worldgen/placed_feature/patch_tall_grass_2.json'))
p['feature']='svinotademon:tall_wheat'
p['placement']=[{"type":"minecraft:count","count":5}]+p['placement'][2:]
json.dump(p,open(D+'worldgen/placed_feature/tall_wheat.json','w'),indent=2)
json.dump({"type":"svinotademon:bus_stop","biomes":"svinotademon:fields","spawn_overrides":{},"step":"surface_structures"},open(D+'worldgen/structure/bus_stop.json','w'))
json.dump({"placement":{"type":"minecraft:random_spread","salt":30030030,"spacing":18,"separation":8},"structures":[{"structure":"svinotademon:bus_stop","weight":1}]},open(D+'worldgen/structure_set/bus_stops.json','w'))
json.dump({"type":"minecraft:block","pools":[{"rolls":1,"conditions":[{"condition":"minecraft:block_state_property","block":"svinotademon:tall_wheat","properties":{"half":"lower"}}],"entries":[{"type":"minecraft:item","name":"minecraft:wheat"}]}]},open(D+'loot_table/blocks/tall_wheat.json','w'))
json.dump({"values":["svinotademon:fields"]},open('src/main/resources/data/minecraft/tags/worldgen/biome/is_overworld.json','w'))
for lang,t in (('ru_ru',{'biome.svinotademon.fields':'Поля','block.svinotademon.tall_wheat':'Высокая пшеница','item.svinotademon.shampur':'Шампур','entity.svinotademon.bus_stop':'Автобусная остановка','entity.svinotademon.bench':'Лавочка'}),
               ('en_us',{'biome.svinotademon.fields':'Fields','block.svinotademon.tall_wheat':'Tall Wheat','item.svinotademon.shampur':'Skewer','entity.svinotademon.bus_stop':'Bus Stop','entity.svinotademon.bench':'Bench'})):
    q=A+f'lang/{lang}.json'; x=json.load(open(q)); x.update(t); json.dump(x,open(q,'w'),ensure_ascii=False,indent='\t')
# картинка шампура для показа
sc=22; img=Image.new('RGB',(48*sc,12*sc),(52,58,66)); d=ImageDraw.Draw(img)
for e in els:
    (x0,y0,z0),(x1,y1,z1)=e['from'],e['to']
    k=[k for k,v in uv.items() if v==e['faces']['up']['uv']][0]
    d.rectangle(((y0+16)*sc,(x0-2)*sc,(y1+16)*sc,(x1-2)*sc),fill=COLORS[k],outline=tuple(int(c*.7) for c in COLORS[k]))
img.save('/home/claude/model/shampur_preview.png')
