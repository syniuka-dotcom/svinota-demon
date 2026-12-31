"""Озвучка Кумасика. Голос: RHVoice Aleksandr-hq (CC BY-SA 4.0). Запуск из корня проекта."""
import json, subprocess, math
ASSETS = 'src/main/resources/assets/svinotademon/'
LINES = [  # (субтитр, что произносится, английский субтитр)
    ("Здарова, %1$s! Да, я тебе, а не мужику на экране.", "Здарова! Да, я тебе, а не мужику на экране.", "Hey, %1$s! Yes, you, not the guy on screen."),
    ("Я Кумасик. Идём забивать свинью. Что может пойти не так?", None, "I'm Kumasik. Let's butcher a pig. What could go wrong?"),
    ("Не стой над душой. Я вижу, что ты сидишь за компьютером.", None, "Stop hovering. I can see you at your computer."),
    ("Не теряй мангал, горилку и Капу. Потом объясню.", None, "Don't lose the grill, the horilka or Kapa. Later."),
    ("Опять кликаешь? Реплики у меня не бесконечные, %1$s.", "Опять кликаешь? Реплики у меня не бесконечные.", "Clicking again? My lines aren't endless, %1$s."),
]
sounds, ru, en, ticks = {}, {}, {}, []
for i, (text, spoken, english) in enumerate(LINES):
    wav, ogg = '/tmp/line.wav', ASSETS + f'sounds/kumasik/{i}.ogg'
    subprocess.run(['RHVoice-test', '-p', 'aleksandr-hq', '-t', '85', '-r', '105', '-o', wav], input=(spoken or text).encode(), check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-ac', '1', '-c:a', 'libvorbis', '-q:a', '5', ogg], check=True)
    sec = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', ogg]))
    ticks.append(math.ceil(sec * 20))
    sounds[f'kumasik.line{i}'] = {"sounds": [f"svinotademon:kumasik/{i}"]}
    ru[f'dialogue.svinotademon.kumasik.{i}'] = 'Кумасик: ' + text
    en[f'dialogue.svinotademon.kumasik.{i}'] = 'Kumasik: ' + english
json.dump(sounds, open(ASSETS + 'sounds.json', 'w'), indent='\t')
for lang, new in (('ru_ru', ru), ('en_us', en)):
    p = ASSETS + f'lang/{lang}.json'
    data = json.load(open(p)); data.update(new)
    json.dump(data, open(p, 'w'), ensure_ascii=False, indent='\t')
print('LINE_TICKS', ticks)
