# VERSION E2 (8 Dec 2026): same as e, but the Sunday post uses photo k06 (teacher in green adjusting students): the owner asked for this photo by sending it.
# Ket Yoga Studio, week of 7-13 Dec 2026, VERSION E. Owner, 8 Dec 2026: "do better research for the posts, learn to use Pinterest references deeply,
# not the first ones you meet". Built after studying real studios' posts (kept in brands/ket/refs/deep, notes in refs/deep/notes.md), not template packs.
# What was taken from them (principles, not copies):
#   - the photo is the hero and stays in its own colour; only a warm brown tone at the top and bottom edges so white type reads
#   - one serif, regular weight, CENTRED, medium size (about 7-8% of the width), one slanted word; one small spaced-caps line
#   - facts (day, hour, address) sit small at the bottom between thin lines
#   - a carousel changes its ground from slide to slide: photo, flat brand colour, photo with rings
# The flat red is read from the studio's own photos (the red cloth and bolster), not from a brand book: none was given. No logo file: the name is set in type.
# Versions a/b (ket_week1.py), c (ket_week1_c.py), d (ket_week1_d.py) are kept.
#   python ket_week1_e.py     then, from ~/lemo-opuscar:   node <this folder>/ket_week1_e_shot.mjs [folder]
import os, shutil
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; OUT = L + 'brands/ket/week-2026-12-07-e2/'; os.makedirs(OUT, exist_ok=True)
for n in ('k03', 'k06', 'k08', 'k12'): shutil.copy(L + f'photos/ket/own/{n}.jpg', OUT + n + '.jpg')
W, RED, CREAM = '#FFFFFF', '#9A3826', '#F6E9DA'
BR = '58,32,18'   # warm brown used for the edge tone
CSS = ("html,body{margin:0;background:#1b1b1b}main{display:grid;grid-template-columns:repeat(5,1080px);gap:0}"
 ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box;font-family:'Noto Sans Armenian',sans-serif;color:#fff;background:#333}.p *{box-sizing:border-box;margin:0}"
 ".a,.t{position:absolute}.t{white-space:nowrap}.c{left:0;width:1080px;text-align:center}.p img{position:absolute;object-fit:cover;display:block}"
 ".h{font-family:'Noto Serif Armenian',serif;font-stretch:88%;font-weight:400;line-height:1.12;letter-spacing:-.012em}.h i,.it{font-style:italic}"
 ".lab{font-size:24px;font-weight:600;letter-spacing:.16em;text-transform:uppercase}")
def photo(src, top=.62, bot=.66, mid=.10, extra='', th=46, bh=40):
    return (f'<img src="{src}.jpg" style="left:0;top:0;width:1080px;height:1350px;{extra}">'
     f'<div class="a" style="left:0;top:0;width:1080px;height:1350px;background:rgba({BR},{mid})"></div>'
     f'<div class="a" style="left:0;top:0;width:1080px;height:1350px;background:linear-gradient(180deg,rgba({BR},{top}) 0%,rgba({BR},0) {th}%)"></div>'
     f'<div class="a" style="left:0;top:0;width:1080px;height:1350px;background:linear-gradient(0deg,rgba({BR},{bot}) 0%,rgba({BR},0) {bh}%)"></div>')
def ln(x, y, w, c=W, o=.8): return f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:1.6px;background:{c};opacity:{o}"></div>'
def brand(c=W): return f'<div class="t c" style="top:74px;font-family:\'Noto Serif Armenian\',serif;font-weight:500;font-size:27px;letter-spacing:.2em;color:{c}">KET YOGA STUDIO</div>'
def foot(c=W, mid=''):
    return (f'<div class="t lab" style="left:76px;top:1236px;font-size:21px;color:{c}">Ծարավ Աղբյուր 55/5</div>'
     f'<div class="t lab" style="right:76px;top:1236px;font-size:21px;color:{c}">+374 93 228732</div>' + (f'<div class="t lab c" style="top:1236px;font-size:21px;color:{c}">{mid}</div>' if mid else ''))
def ring(cx, cy, d, c='rgba(255,255,255,.9)'): return f'<div class="a" style="left:{cx-d/2}px;top:{cy-d/2}px;width:{d}px;height:{d}px;border-radius:50%;border:1.8px solid {c}"></div>'
# 1 · Wednesday 9 Dec: the stretching invitation
P1 = ('<div class="p">' + photo('k08', top=.74, bot=.72, mid=.08, extra='object-position:50% 100%', th=50) + brand() +
 '<div class="t lab c" style="top:164px;font-size:29px">Շաբաթ օրը · 12:00</div>'
 '<div class="t h c" style="top:214px;font-size:92px">Յոգա-սթրեչինգ<br><i>Գայանեի հետ</i></div>'
 + foot() + '</div>')
# 2 · Friday 11 Dec: carousel cover, a question as the hook
C1 = ('<div class="p">' + photo('k03', top=.72, bot=.66, mid=.08, th=52) + brand() +
 '<div class="t h c" style="top:178px;font-size:104px;line-height:1.1">Առաջին անգա՞մ<br>ես <i>յոգայի</i></div>'
 '<div class="t lab c" style="top:1150px;font-size:25px">Երկու բան, որ լավ է իմանալ</div>'
 '<div class="t c" style="top:1228px;font-size:25px;font-weight:600;letter-spacing:.06em">Թերթիր →</div></div>')
# carousel 2: flat brand red, text only
C2 = (f'<div class="p" style="background:{RED};color:{CREAM}">' + brand(CREAM) +
 f'<div class="t lab c" style="top:300px;font-size:24px">2 / 3</div>'
 f'<div class="t h c" style="top:384px;font-size:92px;line-height:1.14">Այստեղ չկա<br><i>«կատարյալ»</i><br>մարմնի չափանիշ</div>'
 + ln(490, 756, 100, CREAM, .7) +
 f'<div class="t h c it" style="top:800px;font-size:50px;line-height:1.26">Ուսուցիչը պրակտիկան<br>հարմարեցնում է քո ռիթմին։</div>' + foot(CREAM) + '</div>')
# carousel 3: three rings, one format in each, over the studio's own still life
def word(cx, cy, w): return ring(cx, cy, 400) + f'<div class="t h it" style="left:{cx-200}px;width:400px;text-align:center;top:{cy-64}px;font-size:54px">{w}</div><div class="t lab" style="left:{cx-200}px;width:400px;text-align:center;top:{cy+18}px;font-size:21px">դասեր</div>'
C3 = ('<div class="p">' + photo('k12', top=.78, bot=.74, mid=.36, th=40) + brand() +
 '<div class="t lab c" style="top:178px;font-size:24px">3 / 3</div>'
 '<div class="t h c" style="top:228px;font-size:84px">Ընտրիր <i>քո ձևաչափը</i></div>'
 + word(540, 572, 'խմբային') + word(356, 872, 'անհատական') + word(724, 872, 'առցանց') +
 '<div class="t lab c" style="top:1150px;font-size:24px">Գրիր մեզ և ընտրիր քոնը</div>' + foot() + '</div>')
# 3 · Sunday 13 Dec: the teachers' story
P3 = ('<div class="p">' + photo('k06', top=.0, bot=.86, mid=.04, extra='object-position:50% 0%', th=10, bh=46) +
 '<div class="t c" style="top:962px;font-family:\'Noto Serif Armenian\',serif;font-weight:500;font-size:23px;letter-spacing:.2em">KET YOGA STUDIO</div>'
 '<div class="t h c" style="top:1006px;font-size:68px;line-height:1.14">Յուրաքանչյուր ուսուցիչ<br>ունի <i>իր պատմությունը</i></div>'
 '<div class="t c" style="top:1172px;font-size:26px;font-weight:500">Մեզ միավորում է յոգան բաց սրտով դասավանդելը</div>'
 + foot() + '</div>')
open(OUT + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wdth,wght@62.5..100,100..900&family=Noto+Serif+Armenian:wdth,wght@62.5..100,100..900&display=swap"><style>' + CSS + '</style><main>' + P1 + C1 + C2 + C3 + P3 + '</main><script>document.fonts.ready.then(()=>{window.READY=true})</script></html>')
print('ok', OUT)
