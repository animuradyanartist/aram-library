# Ket Yoga Studio, week of 7-13 Dec 2026, VERSION D. Owner on version c (8 Dec 2026): "everything came out too gloomy, black and white".
# Same type and shapes as c (light serif headline with one slanted word, thin rings, name at the bottom centre: her two references in brands/ket/refs),
# but the photos stay in COLOUR and light: the studio's warm wall, wood floor, pink and blue. Dark ink text sits on the light parts under a thin ivory wash;
# white text only where the photo is naturally dark. Versions a/b (ket_week1.py) and c (ket_week1_c.py) are kept.
#   python ket_week1_d.py     then, from ~/lemo-opuscar:   node <this folder>/ket_week1_d_shot.mjs [folder]
import os, shutil
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; OUT = L + 'brands/ket/week-2026-12-07-d/'; os.makedirs(OUT, exist_ok=True)
for n in ('k01', 'k03', 'k07', 'k08', 'k10'): shutil.copy(L + f'photos/ket/own/{n}.jpg', OUT + n + '.jpg')
INK, W = '#231C17', '#FFFFFF'
CSS = ("html,body{margin:0;background:#1b1b1b}main{display:grid;grid-template-columns:repeat(5,1080px);gap:0}"
 ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box;font-family:'Noto Sans Armenian',sans-serif;background:#eee}.p *{box-sizing:border-box;margin:0}"
 ".a,.t{position:absolute}.t{white-space:nowrap}.p img{position:absolute;object-fit:cover;display:block}"
 ".h{font-family:'Noto Serif Armenian',serif;font-stretch:84%;font-weight:300;line-height:1.08;letter-spacing:-.012em}.h i,.it{font-style:italic}"
 ".lab{font-size:22px;font-weight:600;letter-spacing:.2em;text-transform:uppercase}")
def photo(src, wash, extra=''): return f'<img src="{src}.jpg" style="left:0;top:0;width:1080px;height:1350px;{extra}"><div class="a" style="left:0;top:0;width:1080px;height:1350px;background:{wash}"></div>'
def name(c): return (f'<div class="t" style="left:0;width:1080px;text-align:center;top:1196px;font-family:\'Noto Serif Armenian\',serif;font-weight:500;font-size:40px;letter-spacing:.1em;color:{c}">KET YOGA STUDIO</div>'
 f'<div class="t" style="left:0;width:1080px;text-align:center;top:1260px;font-size:19px;font-weight:600;letter-spacing:.2em;color:{c}">ԾԱՐԱՎ ԱՂԲՅՈՒՐ 55/5 · +374 93 228732</div>')
def lab(txt, c, right='', size=22): return f'<div class="t lab" style="left:72px;top:88px;font-size:{size}px;color:{c}">{txt}</div>' + (f'<div class="t lab" style="right:72px;top:88px;color:{c}">{right}</div>' if right else '')
def ring(cx, cy, d, c): return f'<div class="a" style="left:{cx-d/2}px;top:{cy-d/2}px;width:{d}px;height:{d}px;border-radius:50%;border:1.6px solid {c}"></div>'
IVW = 'rgba(246,240,230,.34)'
# 1 · Wednesday 9 Dec: the stretching invitation
P1 = ('<div class="p">' + photo('k08', IVW, 'object-position:50% 100%') + lab('Շաբաթ օրը · 12:00', INK, size=30) +
 f'<div class="t h" style="left:68px;top:146px;font-size:100px;color:{INK}">Յոգա-սթրեչինգ<br><i>Գայանեի հետ</i></div>' + name(W) + '</div>')
# 2 · Friday 11 Dec: carousel cover
C1 = ('<div class="p">' + photo('k03', 'rgba(246,240,230,.22)') + lab('Երկու բան, որ լավ է իմանալ', INK, '1 / 3') +
 f'<div class="t h" style="left:68px;top:146px;font-size:96px;color:{INK}">Առաջին անգա՞մ<br>ես <i>յոգայի</i></div>' + name(W) + '</div>')
# carousel 2: one large ring with the statement in it
C2 = ('<div class="p">' + photo('k01', 'rgba(40,24,12,.30)', 'object-position:40% 50%') + lab('Առաջին անգա՞մ ես յոգայի', W, '2 / 3') + ring(540, 590, 760, 'rgba(255,255,255,.8)') +
 f'<div class="t h" style="left:0;width:1080px;text-align:center;top:470px;font-size:68px;font-weight:400;line-height:1.16;color:{W}">Այստեղ չկա<br><i>«կատարյալ»</i><br>մարմնի չափանիշ</div>'
 f'<div class="t" style="left:0;width:1080px;text-align:center;top:1040px;font-size:30px;font-weight:500;color:{W}">Ուսուցիչը պրակտիկան հարմարեցնում է քո ռիթմին։</div>' + name(W) + '</div>')
# carousel 3: three rings, one format in each
def word(cy, w): return ring(540, cy, 330, 'rgba(255,255,255,.85)') + f'<div class="t h it" style="left:0;width:1080px;text-align:center;top:{cy-40}px;font-size:58px;font-weight:400;line-height:1.2;color:{W}">{w}</div>'
C3 = ('<div class="p">' + photo('k10', 'rgba(40,24,12,.36)') + lab('Ընտրիր քո ձևաչափը', W, '3 / 3') + word(330, 'խմբային') + word(634, 'անհատական') + word(938, 'առցանց') + name(W) + '</div>')
# 3 · Sunday 13 Dec: the teachers' story, the headline on the pink T-shirt
P3 = ('<div class="p">' + photo('k07', 'rgba(246,240,230,.10)') + lab('Մեր ուսուցիչները', INK) +
 f'<div class="t h" style="left:300px;top:850px;font-size:76px;font-weight:400;color:{INK}">Յուրաքանչյուր<br>ուսուցիչ ունի<br><i>իր պատմությունը</i></div>' + name(INK) + '</div>')
open(OUT + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wdth,wght@62.5..100,100..900&family=Noto+Serif+Armenian:wdth,wght@62.5..100,100..900&display=swap"><style>' + CSS + '</style><main>' + P1 + C1 + C2 + C3 + P3 + '</main><script>document.fonts.ready.then(()=>{window.READY=true})</script></html>')
print('ok', OUT)
