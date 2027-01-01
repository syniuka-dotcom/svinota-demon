"""Записывает модели персонажей в файлы для игры. Запуск из корня проекта."""
import numpy as np
from PIL import Image, ImageDraw
g={'__name__':'npcs'}; exec(open('tools/npcs.py').read(),g)
A='src/main/resources/assets/svinotademon/'
def save(name,build,split=None):
    g['parts'].clear(); build()
    with open(A+f'models/{name}.tris','w') as f:
        for part,fs in g['parts'].items():
            for a,b,c,col in fs:
                p=split((a+b+c)/3) if split else part
                f.write(p+' '+' '.join('%.4f'%v for v in (*a,*b,*c))+' %02x%02x%02x\n'%col)
    print(name,sum(map(len,g['parts'].values())))
def boar_parts(m):
    if m[1]<.30 and abs(m[0])>.07: return 'leg_'+('f' if m[2]>0 else 'b')+('l' if m[0]>0 else 'r')
    return 'body'
save('disketych',lambda:g['build_disketych']())
save('disketych_cry',lambda:g['build_disketych'](True))
save('kabanchik',g['build_boar'],boar_parts)
save('driver',g['build_driver'])
save('tractor',g['build_tractor'])
# пластинка
im=Image.new('RGBA',(32,32)); d=ImageDraw.Draw(im)
d.ellipse((2,2,29,29),fill=(28,26,28,255)); d.ellipse((5,5,26,26),outline=(70,66,70,255)); d.ellipse((8,8,23,23),outline=(70,66,70,255))
d.ellipse((11,11,20,20),fill=(236,184,40,255)); d.ellipse((14,14,17,17),fill=(40,90,190,255))
im.save(A+'textures/item/kobanchik_disc.png')
