# RS Wedding Design in a new delicate, classic look (owner, 2026-11-29: the bold packages did not suit a wedding brand).
# A SAMPLE of a possible sixth package ("Նուրբ"): thin serif headlines (Noto Serif Armenian), ivory / black / gold, hairline frames,
# no characters (photo and simple templates only), few words, and every photo toned the same warm, light way.
# Same facts as brands/rs_wedding.py; photos are the same free Unsplash stock (NOT the brand's own work); logo from the owner.
import os, sys
from PIL import Image
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
PH = L + 'photos/rs-wedding/'; OUT = L + 'brands/rs-wedding/elegant/'; D = OUT + 'x/set/'
INK, IVORY, BLUSH, GOLD, PALE = '#1E1B18', '#FBF7F0', '#EFE3DA', '#A8824A', '#D9BC85'
NAMES = ['photo-decor', 'simple-services', 'photo-table', 'simple-about', 'photo-photozone', 'simple-coffee', 'photo-furshet', 'simple-follow', 'photo-flowers']
if 'export' in sys.argv:
    os.makedirs(OUT + 'posts', exist_ok=True); s = Image.open(D + 'sheet/t_0.jpg')
    for i, n in enumerate(NAMES): s.crop(((i % 3) * 1080, (i // 3) * 1350, (i % 3 + 1) * 1080, (i // 3 + 1) * 1350)).save(f'{OUT}posts/{i+1:02d}-{n}.jpg', quality=92)
    s.resize((1620, 2025), Image.LANCZOS).save(OUT + 'rs-wedding-9.jpg', quality=88); sys.exit()
os.makedirs(D, exist_ok=True)
for n in ('w1', 'w2', 'w3', 'w5', 'w6'):
    im = Image.open(PH + n + '.jpg').convert('RGB'); r = min(1, 1600 / max(im.size)); im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS).save(D + n + '.jpg', quality=90)
src = Image.open(PH + 'logo-source.png').convert('L'); box = src.point(lambda v: 255 if v < 200 else 0).getbbox(); src = src.crop((box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6)); src = src.resize((src.width * 2, src.height * 2), Image.LANCZOS)
for kind, col in (('dark', INK), ('light', IVORY), ('gold', GOLD)):
    im = Image.new('RGBA', src.size, tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (0,)); im.putalpha(src.point(lambda v: 255 - v)); im.save(f'{D}logo-{kind}.png')
TONE = 'filter:saturate(.72) sepia(.14) brightness(1.05) contrast(.96)'   # one warm, light tone for every photo
def lab(text, style): return f'<div class="lab" style="{style}">{text}</div>'
def orn(top, col, left=440, w=200): return (f'<div class="a" style="left:{left}px;top:{top}px;width:{w}px;height:1px;background:{col}"></div>'
                                            f'<div class="a" style="left:{left + w // 2 - 6}px;top:{top - 6}px;width:12px;height:12px;background:{col};transform:rotate(45deg)"></div>')
def full(img, pos, label, a, b, line):      # the whole photo, hairline frame, headline at the bottom
    return (f'<div class="p v7" style="background:{INK};color:{IVORY}"><img src="{img}.jpg" style="inset:0;width:100%;height:100%;object-position:{pos};{TONE}">'
            f'<div class="a" style="inset:0;background:linear-gradient(180deg,rgba(30,27,24,.30),rgba(30,27,24,0) 26%,rgba(30,27,24,0) 46%,rgba(30,27,24,.78) 100%)"></div>'
            f'<div class="a" style="inset:44px;border:1.5px solid rgba(251,247,240,.85)"></div>' + lab(label, 'left:0;width:1080px;text-align:center;top:92px')
            + f'<h1 style="left:90px;width:900px;text-align:center;bottom:228px;font-size:96px">{a}<br>{b}</h1>' + orn(1150, IVORY)
            + f'<div class="b" style="left:90px;width:900px;text-align:center;bottom:112px">{line}</div></div>')
def arch(img, pos, label, a, line):         # photo in an arch on ivory, gold hairline around it
    return (f'<div class="p v7" style="background:{IVORY};color:{INK}">' + lab(label, 'left:0;width:1080px;text-align:center;top:84px;color:' + GOLD)
            + f'<div class="a" style="left:226px;top:160px;width:628px;height:800px;border:1.5px solid {GOLD};border-radius:314px 314px 0 0"></div>'
            f'<img src="{img}.jpg" style="left:246px;top:180px;width:588px;height:780px;border-radius:294px 294px 0 0;object-position:{pos};{TONE}">'
            f'<h1 style="left:90px;width:900px;text-align:center;top:1010px;font-size:104px">{a}</h1>' + orn(1178, GOLD)
            + f'<div class="b" style="left:90px;width:900px;text-align:center;top:1208px">{line}</div></div>')
def band(img, pos, label, a, line):         # photo above, calm ivory band below
    return (f'<div class="p v7" style="background:{IVORY};color:{INK}"><img src="{img}.jpg" style="left:44px;top:44px;width:992px;height:850px;object-position:{pos};{TONE}">'
            f'<div class="a" style="inset:44px;border:1.5px solid {GOLD}"></div>' + lab(label, 'left:100px;top:946px;color:' + GOLD)
            + f'<h1 style="left:100px;top:990px;font-size:120px">{a}</h1><div class="a" style="left:100px;top:1178px;width:880px;height:1px;background:{GOLD}"></div>'
            f'<div class="b" style="left:100px;top:1204px">{line}</div></div>')
def services():
    rows = ''.join(f'<div class="num" style="left:150px;top:{y}px;color:{PALE}">{n}</div><h1 style="left:290px;top:{y + 6}px;font-size:{fs}px">{t}</h1>'
                   + (f'<div class="a" style="left:150px;top:{y + 150}px;width:780px;height:1px;background:rgba(217,188,133,.45)"></div>' if n != '03' else '')
                   for n, t, y, fs in (('01', 'Դեկորներ', 420, 76), ('02', 'Ֆուրշետներ', 620, 76), ('03', 'Հարսանեկան<br>պարագաներ', 820, 76)))
    return (f'<div class="p v7" style="background:{INK};color:{IVORY}"><div class="a" style="inset:44px;border:1.5px solid {PALE}"></div><div class="a" style="inset:60px;border:1px solid rgba(217,188,133,.4)"></div>'
            + lab('Մեր ծառայությունները', 'left:0;width:1080px;text-align:center;top:190px;color:' + PALE) + orn(280, PALE) + rows
            + f'<img src="logo-light.png" style="object-fit:contain;left:420px;top:1130px;width:240px;height:116px;opacity:.9"></div>')
def about():
    return (f'<div class="p v7" style="background:{IVORY};color:{INK}"><div class="a" style="inset:44px;border:1.5px solid {GOLD}"></div><div class="a" style="inset:60px;border:1px solid rgba(168,130,74,.4)"></div>'
            f'<img src="logo-dark.png" style="object-fit:contain;left:340px;top:150px;width:400px;height:192px">' + orn(420, GOLD)
            + f'<h1 style="left:130px;width:820px;text-align:center;top:500px;font-size:76px;line-height:1.32">Հարսանիքից<br>մինչև ծննդյան օր<br>և այն ամենը,<br>ինչ դրանց միջև է</h1>'
            + lab('Ռուզաննա և Սվետլանա', 'left:0;width:1080px;text-align:center;top:1150px;color:' + GOLD) + '</div>')
def coffee():
    return (f'<div class="p v7" style="background:{BLUSH};color:{INK}"><div class="a" style="inset:44px;border:1.5px solid {INK}"></div>'
            + lab('Նոր ծառայություն', 'left:0;width:1080px;text-align:center;top:300px;color:' + GOLD) + orn(388, GOLD)
            + f'<h1 style="left:90px;width:900px;text-align:center;top:460px;font-size:150px;line-height:1.16">Թեյ<br>և սուրճ</h1>'
            f'<div class="b" style="left:140px;width:800px;text-align:center;top:860px">Ձեր միջոցառմանը։<br>Նաև սուրճ ավազի վրա։</div>'
            + lab('RS Wedding Design', 'left:0;width:1080px;text-align:center;top:1170px') + '</div>')
def follow():
    return (f'<div class="p v7" style="background:{IVORY};color:{INK}"><div class="a" style="left:190px;top:170px;width:700px;height:1010px;border:1.5px solid {GOLD};border-radius:350px 350px 0 0"></div>'
            + lab('Instagram', 'left:0;width:1080px;text-align:center;top:330px;color:' + GOLD)
            + f'<h1 style="left:190px;width:700px;text-align:center;top:420px;font-size:96px;line-height:1.2">Միացեք<br>մեր էջին</h1>' + orn(700, GOLD)
            + f'<div class="b" style="left:240px;width:600px;text-align:center;top:750px">Գաղափարներ և աշխատանքի ընթացքը</div>'
            f'<img src="logo-gold.png" style="object-fit:contain;left:400px;top:940px;width:280px;height:136px">'
            + lab('@rs_wedding_design', 'left:0;width:1080px;text-align:center;top:1224px;text-transform:none;letter-spacing:.12em') + '</div>')
POSTS = [full('w6', '50% 50%', 'RS Wedding Design', 'Ձեր օրը՝', 'մեր ձևավորմամբ', 'Հարսանիք · Ծնունդ · Մկրտություն'), services(), arch('w2', '50% 55%', 'Դեկոր', 'Սեղանի դեկոր', 'Ամեն մանրուք՝ ձեր տոնի համար'),
         about(), full('w1', '50% 70%', 'Դեկոր', 'Ֆոտոզոնա', 'և ծաղիկներ', 'Հարսի սենյակ · Պրեզիդիում'), coffee(),
         band('w3', '50% 55%', 'Ծառայություն', 'Ֆուրշետ', 'Ձեր հյուրերի համար՝ ցանկացած միջոցառման։'), follow(), full('w5', '50% 50%', 'RS Wedding Design', 'Ծաղիկներ', 'ձեր տոնին', 'Հարսանիքից մինչև ծննդյան օր')]
CSS = ("html,body{margin:0;background:#1b1b1b}main{zoom:1;display:grid;grid-template-columns:repeat(3,1080px);gap:0}"
       ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box;font-family:'Noto Sans Armenian',system-ui,sans-serif}.p *{box-sizing:border-box;margin:0}.a{position:absolute}"
       ".v7 img{position:absolute;object-fit:cover;display:block}.v7 h1{position:absolute;font-family:'Noto Serif Armenian',serif;font-weight:300;line-height:1.16;letter-spacing:.005em}"
       ".v7 .num{position:absolute;font-family:'Noto Serif Armenian',serif;font-weight:300;font-size:92px;line-height:1}"
       ".v7 .b{position:absolute;font-family:'Noto Serif Armenian',serif;font-size:36px;font-weight:400;line-height:1.5}"
       ".v7 .lab{position:absolute;font-size:25px;font-weight:600;letter-spacing:.34em;text-transform:uppercase;line-height:1.3}")
h = open(L + 'variants/pk-premium-frames/set/index.html').read(); tail = h[h.index('</main>'):].replace(",.sw'", ",.sw,.lab'")
open(D + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@400;600;700&family=Noto+Serif+Armenian:wght@300;400;500&display=swap"><style>'
                                  + CSS + '</style><main>' + ''.join(POSTS) + tail)
import json; json.dump(dict(dark=INK, light=IVORY, soft=BLUSH, strong=GOLD, bright=PALE, pop=GOLD), open(OUT + 'group.json', 'w')); print('ok', len(POSTS))
