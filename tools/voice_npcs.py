"""Озвучка остальных персонажей и мелодия-гопак. Запуск из корня проекта."""
import json, subprocess, math, wave
import numpy as np
A='src/main/resources/assets/svinotademon/'
VOICES={  # кто: (имя, высота голоса, скорость, реплики)
 'disketych':('Дискетыч',160,120,[
   "Привет! Я Дискетыч! Кажется, ты играешь. Помочь?",
   "Показать тебе, где у мышки правая кнопка?",
   "Я сохранил твой прогресс. Шучу. Не сохранил.",
   "Почему меня никто не зовёт? Я же полезный!",
   "Ай! За что?! Я же просто хотел помочь!"]),
 'driver':('Тракторист',65,100,[
   "Эй! А сколько будет сто плюс двести?",
   "Ну скажи: триста. Ну чего тебе стоит?",
   "В чат напиши. Я же вижу, у тебя клавиатура.",
   "Ха-ха-ха! Написал! Сам написал! Ой, не могу!"]),
}
sounds=json.load(open(A+'sounds.json')); lang=json.load(open(A+'lang/ru_ru.json')); en=json.load(open(A+'lang/en_us.json'))
ticks={}
def ogg(wav,out):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',wav,'-ac','1','-c:a','libvorbis','-q:a','3',out],check=True)
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',out]))
for who,(name,pitch,rate,lines) in VOICES.items():
    subprocess.run(['mkdir','-p',A+f'sounds/{who}'],check=True); ticks[who]=[]
    for i,text in enumerate(lines):
        subprocess.run(['RHVoice-test','-p','aleksandr-hq','-t',str(pitch),'-r',str(rate),'-o','/tmp/l.wav'],input=text.encode(),check=True)
        ticks[who].append(math.ceil(ogg('/tmp/l.wav',A+f'sounds/{who}/{i}.ogg')*20))
        sounds[f'{who}.line{i}']={"sounds":[f"svinotademon:{who}/{i}"]}
        lang[f'dialogue.svinotademon.{who}.{i}']=f'{name}: {text}'
        en[f'dialogue.svinotademon.{who}.{i}']=f'{name}: {text}'
# гопак: своя простая мелодия, играет, если не установлен ресурспак
R=22050; beat=60/150
def note(m,dur,vol,kind):
    t=np.arange(int(R*dur))/R; f=440*2**((m-69)/12)
    w=np.sign(np.sin(2*np.pi*f*t))*.35 if kind=='sq' else np.sin(2*np.pi*f*t)
    return w*vol*np.exp(-t*(5 if kind=='sq' else 8))
melody=[69,72,76,72,74,71,68,71, 69,72,76,81,80,76,71,76, 77,74,69,74,76,72,69,72, 71,68,64,68,69,76,69,69]
bass=[45,52,45,52,40,52,40,52]
out=np.zeros(int(R*beat/2*len(melody))+R)
for i,m in enumerate(melody):
    s=int(i*beat/2*R); n=note(m,beat/2,.5,'sq'); out[s:s+len(n)]+=n
for i in range(len(melody)//2):
    s=int(i*beat*R); n=note(bass[(i//2)%8] if i%2==0 else bass[(i//2)%8]+12,beat*.8,.45,'sin'); out[s:s+len(n)]+=n
loop=out[:int(R*beat/2*len(melody))]; full=np.tile(loop,int(203*R/len(loop))+1)[:203*R]
full=(full/np.abs(full).max()*.7*32767).astype('<i2')
with wave.open('/tmp/g.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes(full.tobytes())
subprocess.run(['mkdir','-p',A+'sounds/music'],check=True); ogg('/tmp/g.wav',A+'sounds/music/kobanchik.ogg')
sounds['music.kobanchik']={"sounds":[{"name":"svinotademon:music/kobanchik","stream":True}]}
json.dump(sounds,open(A+'sounds.json','w'),indent='\t')
lang.update({'entity.svinotademon.disketych':'Дискетыч','entity.svinotademon.kabanchik':'Кабанчик','entity.svinotademon.driver':'Тракторист','entity.svinotademon.tractor':'Трактор',
 'item.svinotademon.disketych_spawn_egg':'Яйцо призыва Дискетыча','item.svinotademon.kabanchik_spawn_egg':'Яйцо призыва Кабанчика','item.svinotademon.driver_spawn_egg':'Яйцо призыва Тракториста',
 'item.svinotademon.kobanchik_disc':'Пластинка','jukebox_song.svinotademon.kobanchik':'Кобанчик'})
en.update({'entity.svinotademon.disketych':'Disketych','entity.svinotademon.kabanchik':'Kabanchik','entity.svinotademon.driver':'Tractor Driver','entity.svinotademon.tractor':'Tractor',
 'item.svinotademon.disketych_spawn_egg':'Disketych Spawn Egg','item.svinotademon.kabanchik_spawn_egg':'Kabanchik Spawn Egg','item.svinotademon.driver_spawn_egg':'Tractor Driver Spawn Egg',
 'item.svinotademon.kobanchik_disc':'Music Disc','jukebox_song.svinotademon.kobanchik':'Kobanchik'})
for n,d in (('ru_ru',lang),('en_us',en)): json.dump(d,open(A+f'lang/{n}.json','w'),ensure_ascii=False,indent='\t')
J='src/main/java/com/syniuka/svinotademon/Voices.java'
arr=lambda v:', '.join(map(str,v))
open(J,'w').write(f'''package com.syniuka.svinotademon;

/** Длина реплик в тиках. Файл создаётся скриптом tools/voice_npcs.py. */
public final class Voices {{
	public static final int[] DISKETYCH = {{{arr(ticks['disketych'])}}};
	public static final int[] DRIVER = {{{arr(ticks['driver'])}}};
}}
''')
print(ticks)
