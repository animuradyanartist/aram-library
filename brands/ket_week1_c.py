# Ket Yoga Studio, week of 7-13 Dec 2026, VERSION C: the same three posts in the look of the two references the owner sent on 8 Dec 2026
# (kept in brands/ket/refs/owner-1.webp, owner-2.webp):
#   owner-1  grainy black-and-white photo, three thin circles down the middle, one italic serif word in each
#   owner-2  black-and-white photo, small spaced label, large light serif headline with one italic word, a short line under it, the name at the bottom centre
# Every photo is the studio's own (photos/ket/own), turned black-and-white with film grain. Versions a/b (ket_week1.py) are kept in week-2026-12-07/.
# Noto Serif Armenian has no true italic: the browser slants it. No logo file, no brand book.
#   python ket_week1_c.py     then, from ~/lemo-opuscar:   node <this folder>/ket_week1_c_shot.mjs [folder]
import os, shutil
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; OUT = L + 'brands/ket/week-2026-12-07-c/'; os.makedirs(OUT, exist_ok=True)
for n in ('k01', 'k04', 'k05', 'k09', 'k10'): shutil.copy(L + f'photos/ket/own/{n}.jpg', OUT + n + '.jpg')
GRAIN = "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 .9 0'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>\")"
CSS = ("html,body{margin:0;background:#1b1b1b}main{display:grid;grid-template-columns:repeat(5,1080px);gap:0}"
 ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box;font-family:'Noto Sans Armenian',sans-serif;color:#fff;background:#222}.p *{box-sizing:border-box;margin:0}"
 ".a,.t{position:absolute}.t{white-space:nowrap}.p img{position:absolute;object-fit:cover;display:block;filter:grayscale(1) contrast(1.06)}"
 ".h{font-family:'Noto Serif Armenian',serif;font-stretch:84%;font-weight:300;line-height:1.08;letter-spacing:-.012em}.h i,.it{font-style:italic}"
 ".lab{font-size:22px;font-weight:500;letter-spacing:.2em;text-transform:uppercase}"
 f".gr{{position:absolute;left:0;top:0;width:1080px;height:1350px;background:{GRAIN};opacity:.30;mix-blend-mode:overlay}}")
def photo(src, v, extra=''): return f'<img src="{src}.jpg" style="left:0;top:0;width:1080px;height:1350px;{extra}"><div class="a" style="left:0;top:0;width:1080px;height:1350px;background:rgba(18,18,18,{v})"></div><div class="gr"></div>'
def name(): return ('<div class="t" style="left:0;width:1080px;text-align:center;top:1196px;font-family:\'Noto Serif Armenian\',serif;font-weight:400;font-size:40px;letter-spacing:.1em">KET YOGA STUDIO</div>'
 '<div class="t" style="left:0;width:1080px;text-align:center;top:1260px;font-size:19px;font-weight:500;letter-spacing:.2em">ԾԱՐԱՎ ԱՂԲՅՈՒՐ 55/5 · +374 93 228732</div>')
def lab(txt, right=''): return f'<div class="t lab" style="left:72px;top:92px">{txt}</div>' + (f'<div class="t lab" style="right:72px;top:92px">{right}</div>' if right else '')
def ring(cx, cy, d): return f'<div class="a" style="left:{cx-d/2}px;top:{cy-d/2}px;width:{d}px;height:{d}px;border-radius:50%;border:1.4px solid rgba(255,255,255,.72)"></div>'
# 1 · Wednesday 9 Dec: the stretching invitation (look of owner-2)
P1 = ('<div class="p">' + photo('k05', .30, 'object-position:50% 100%') + '<div class="t lab" style="left:72px;top:84px;font-size:30px;font-weight:600">Շաբաթ օրը · 12:00</div>' +
 '<div class="t h" style="left:68px;top:150px;font-size:112px">Յոգա-սթրեչինգ<br><i>Գայանեի հետ</i></div>'
 '<div class="t" style="left:72px;top:424px;font-size:30px;font-weight:400">Գրանցվելու համար՝ WhatsApp</div>' + name() + '</div>')
# 2 · Friday 11 Dec: carousel cover (owner-2)
C1 = ('<div class="p">' + photo('k09', .34, 'object-position:50% 62%') + lab('Երկու բան, որ լավ է իմանալ', '1 / 3') +
 '<div class="t h" style="left:68px;top:150px;font-size:124px">Առաջին<br>անգա՞մ ես<br><i>յոգայի</i></div>' + name() + '</div>')
# carousel 2: one large ring with the statement in it (owner-1)
C2 = ('<div class="p">' + photo('k01', .46, 'object-position:40% 50%') + lab('Առաջին անգա՞մ ես յոգայի', '2 / 3') + ring(540, 590, 760) +
 '<div class="t h" style="left:0;width:1080px;text-align:center;top:470px;font-size:68px;line-height:1.16">Այստեղ չկա<br><i>«կատարյալ»</i><br>մարմնի չափանիշ</div>'
 '<div class="t" style="left:0;width:1080px;text-align:center;top:1040px;font-size:30px;font-weight:400">Ուսուցիչը պրակտիկան հարմարեցնում է քո ռիթմին։</div>' + name() + '</div>')
# carousel 3: three rings, one format in each (owner-1)
def word(cy, w): return ring(540, cy, 330) + f'<div class="t h it" style="left:0;width:1080px;text-align:center;top:{cy-40}px;font-size:58px;line-height:1.2">{w}</div>'
C3 = ('<div class="p">' + photo('k10', .50, 'object-position:50% 50%') + lab('Ընտրիր քո ձևաչափը', '3 / 3') + word(330, 'խմբային') + word(634, 'անհատական') + word(938, 'առցանց') + name() + '</div>')
# 3 · Sunday 13 Dec: the teachers' story (owner-2, headline low because the top of this photo is busy)
P3 = ('<div class="p">' + photo('k04', .38, 'transform:scale(1.2);transform-origin:0% 28%') + lab('Մեր ուսուցիչները') +
 '<div class="t h" style="left:68px;top:744px;font-size:92px">Յուրաքանչյուր<br>ուսուցիչ ունի<br><i>իր պատմությունը</i></div>'
 '<div class="t" style="left:72px;top:1076px;font-size:28px;font-weight:400">Մեզ միավորում է յոգան բաց սրտով դասավանդելը</div>' + name() + '</div>')
open(OUT + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wdth,wght@62.5..100,100..900&family=Noto+Serif+Armenian:wdth,wght@62.5..100,100..900&display=swap"><style>' + CSS + '</style><main>' + P1 + C1 + C2 + C3 + P3 + '</main><script>document.fonts.ready.then(()=>{window.READY=true})</script></html>')
print('ok', OUT)
