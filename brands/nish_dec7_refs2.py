# SECOND SET (owner, 8 Dec 2026: "do the same with this picture"): same five looks, all on the new render photos/nish/own/own4. First set kept in dec7-refs.
# Nish Design Studio: the plan's post of 7 Dec 2026 ("A room that grows with them" = «Սենյակ, որը մեծանում է նրանց հետ»), one static picture,
# in FIVE looks, each modelled on one reference the owner sent on 8 Dec 2026 (kept in brands/nish/dec7-refs/ref/1..5.webp):
#   1 blurred photo + sharp square inset, corner brackets, header line, quote below, signature      2 photo cut into round-cornered tiles on a grid, serif headline, footer pill
#   3 dark whole photo, tight grotesk headline in a thin ellipse with a sparkle, pill, arrow          4 thirds grid, circles, heavy condensed capitals, plus marks, vertical date
#   5 magazine page: one huge thin vertical word with heavy words beside it, small text block
# Earlier tries are kept: week-2026-12-07 (A), week-2026-12-07-b (B), dec7-five. Photos = the studio's own three renders (a bedroom with a desk, NOT a kids' room).
#   python nish_dec7_refs.py     then, from ~/lemo-opuscar:   node <this folder>/nish_dec7_refs_shot.mjs [folder]
import os, shutil
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; OUT = L + 'brands/nish/dec7-refs-2/'; os.makedirs(OUT, exist_ok=True)
for k, n in (('a', 'own4'), ('b', 'own4'), ('c', 'own4')): shutil.copy(L + f'photos/nish/own/{n}.jpg', OUT + k + '.jpg')
shutil.copy(L + 'variants/pk-clean-line/set/bebas.ttf', OUT)
W = '#FFFFFF'; IV = '#F6F2EA'; DK = '#17120E'
CSS = ("@font-face{font-family:'bebas';src:url('bebas.ttf')}html,body{margin:0;background:#1b1b1b}main{display:grid;grid-template-columns:repeat(5,1080px);gap:0}"
 ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box;font-family:'Noto Sans Armenian',sans-serif;color:#fff}.p *{box-sizing:border-box;margin:0}"
 ".a,.t{position:absolute}.t{white-space:nowrap}.p img{position:absolute;object-fit:cover;display:block}")
def full(src, v=0, extra=''): return f'<img src="{src}.jpg" style="left:0;top:0;width:1080px;height:1350px;{extra}">' + (f'<div class="a" style="left:0;top:0;width:1080px;height:1350px;background:rgba(18,13,9,{v})"></div>' if v else '')
def ln(x, y, w, h, c=W): return f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{c}"></div>'
# ---------- 1 ----------
V1 = ('<div class="p">' + full('c', .34, 'filter:blur(60px);transform:scale(2.3);transform-origin:0% 45%') +
 f'<div class="t" style="left:214px;top:122px;font-size:30px;font-weight:600;font-stretch:80%;line-height:1.22">Nish<br>Design Studio</div>' + ln(470, 150, 190, 3) +
 f'<div class="t" style="right:214px;top:124px;font-size:22px;font-style:italic;font-stretch:85%">7 դեկտեմբերի 2026</div><div class="t" style="right:214px;top:168px;font-size:22px;font-style:italic;font-stretch:85%">Ինտերիերի դիզայն</div>'
 f'<div class="t" style="right:214px;top:306px;font-size:22px;font-style:italic;font-stretch:85%">instagram.com/nish.design.studio</div>'
 + ln(170, 316, 260, 3) + ln(170, 316, 3, 260) + ln(650, 1016, 260, 3) + ln(907, 756, 3, 263) +
 f'<img src="b.jpg" style="left:214px;top:360px;width:652px;height:612px;object-position:38% 62%">'
 f'<div class="t" style="left:214px;top:1040px;font-family:\'Noto Serif Armenian\',serif;font-size:88px;font-weight:700;line-height:.6;height:50px">”</div>'
 f'<div class="t" style="left:214px;top:1104px;font-size:44px;font-weight:700;font-style:italic;font-stretch:85%;line-height:1.24">Սենյակ, որը մեծանում է<br>նրանց հետ</div>'
 f'<div class="t" style="left:214px;top:1244px;font-family:\'Imperial Script\',cursive;font-size:42px">Nish Design Studio</div></div>')
# ---------- 2 ----------
def tile(x0, y0, x1, y1, rad): return f'<div class="a" style="left:{x0}px;top:{y0}px;width:{x1-x0}px;height:{y1-y0}px;border-radius:{rad};background:url(a.jpg) -{x0}px -{y0}px/1080px 1350px;overflow:hidden"><div style="position:absolute;inset:0;background:rgba(18,13,9,.36)"></div></div>'
GL = 'rgba(255,255,255,.34)'
V2 = (f'<div class="p" style="background:{IV}">' + tile(0, 0, 770, 420, '0') + tile(770, 0, 1080, 420, '0') + tile(0, 420, 150, 830, '0') + tile(150, 420, 770, 830, '0')
 + tile(770, 420, 1080, 830, '0 0 0 210px') + tile(0, 830, 770, 1350, '0 0 250px 0') + tile(770, 830, 1080, 1350, '210px 0 0 0')
 + ln(150, 0, 1.3, 1350, GL) + ln(770, 0, 1.3, 1350, GL) + ln(0, 110, 1080, 1.3, GL) + ln(0, 420, 1080, 1.3, GL) + ln(0, 830, 1080, 1.3, GL) + ln(0, 1230, 1080, 1.3, GL) +
 f'<div class="t" style="left:190px;top:146px;font-family:\'Noto Serif Armenian\',serif;font-stretch:87%;font-size:76px;font-weight:400;line-height:1.08;letter-spacing:-.01em;color:{IV}">Սենյակ, որը<br>մեծանում է<br>նրանց հետ</div>'
 f'<div class="t" style="left:190px;top:916px;font-size:32px;font-weight:400;line-height:1.3;color:{IV}">Այսօր՝ խաղի անկյուն։</div><div class="t" style="left:190px;top:976px;font-size:32px;font-weight:400;line-height:1.3;color:{IV}">Վաղը՝ դասերի սեղան։</div>'
 f'<div class="a" style="left:190px;top:1262px;width:52px;height:52px;border-radius:50%;background:{IV};color:{DK};font-weight:700;font-size:24px;text-align:center;line-height:50px">N</div><div class="t" style="left:258px;top:1272px;font-size:24px;font-weight:500;color:{IV}">nish.design.studio</div>'
 f'<div class="t" style="right:56px;top:1262px;font-size:21px;font-weight:500;color:{IV};border:1.3px solid rgba(255,255,255,.6);border-radius:999px;padding:9px 18px 12px">Պահել հետոյի համար</div></div>')
# ---------- 3 ----------
SPARK = '<svg class="a" style="left:{x}px;top:{y}px" width="{s}" height="{s}" viewBox="0 0 100 100"><path fill="#fff" d="M50 0C53 30 70 47 100 50C70 53 53 70 50 100C47 70 30 53 0 50C30 47 47 30 50 0Z"/></svg>'
V3 = ('<div class="p">' + full('c', .42) +
 f'<div class="t" style="left:108px;top:94px;font-size:30px;font-weight:700">Nish Design Studio</div>'
 f'<div class="t" style="right:72px;top:78px;font-size:28px;font-weight:700;border:2.4px solid #fff;border-radius:999px;padding:13px 38px 17px">Հետևեք մեզ</div>'
 f'<div class="a" style="left:262px;top:470px;width:660px;height:390px;border:1.4px solid rgba(255,255,255,.62);border-radius:50%;transform:rotate(-7deg)"></div>'
 f'<div class="t" style="left:300px;top:520px;font-size:90px;font-weight:500;line-height:1.02;letter-spacing:-.03em">Սենյակ, որը<br>մեծանում է<br>նրանց հետ</div>'
 + SPARK.format(x=800, y=622, s=70) +
 '<svg class="a" style="left:900px;top:1218px" width="74" height="40" viewBox="0 0 74 40"><path d="M2 20H70M54 6L70 20L54 34" fill="none" stroke="#fff" stroke-width="3.4"/></svg></div>')
# ---------- 4 ----------
def plus(x, y): return ln(x - 12, y - 1, 26, 2.6) + ln(x - 1, y - 12, 2.6, 26)
def circ(x, y, d): return f'<div class="a" style="left:{x}px;top:{y}px;width:{d}px;height:{d}px;border:2.2px solid #fff;border-radius:50%"></div>'
V4 = ('<div class="p">' + full('a', .30) + ln(360, 0, 2, 1350) + ln(720, 0, 2, 1350) + ln(0, 450, 1080, 2) + ln(0, 900, 1080, 2) + circ(500, 226, 470) + circ(108, 760, 470) + plus(122, 126) + plus(958, 126) +
 f'<div class="t" style="left:112px;top:240px;font-size:32px;font-weight:400;letter-spacing:.04em">#N07</div>'
 f'<div class="t" style="left:108px;top:282px;font-family:bebas;font-size:168px;line-height:1.0;letter-spacing:.005em">Սենյակ, որը<br>մեծանում է</div>'
 f'<div class="t" style="left:112px;top:636px;font-family:bebas;font-size:96px;line-height:1.05;letter-spacing:.01em">նրանց հետ</div>'
 f'<div class="t" style="left:150px;top:800px;font-size:24px;font-weight:500;line-height:1.3;text-align:center">X<br>X<br>X</div>'
 f'<div class="t" style="right:108px;top:940px;font-size:50px;font-weight:300;line-height:1.08;text-align:center">07<br>–<br>12<br>–<br>20<br>26</div>'
 f'<div class="t" style="left:108px;top:1236px;font-family:bebas;font-size:40px;letter-spacing:.02em">@NISH.DESIGN.STUDIO</div></div>')
# ---------- 5 ----------
def vert(x, y, txt, style): return f'<div class="t" style="left:{x}px;top:{y}px;transform-origin:0 0;transform:rotate(90deg);{style}">{txt}</div>'
V5 = ('<div class="p">' + full('b', .42, 'object-position:50% 50%') +
 vert(500, 84, 'ՍԵՆՅԱԿ, ՈՐԸ', 'font-size:100px;font-weight:800;font-stretch:75%;line-height:1;letter-spacing:.01em') +
 vert(374, 84, 'ՄԵԾԱՆՈՒՄ Է', 'font-size:160px;font-weight:250;line-height:1;letter-spacing:.02em;font-stretch:100%') +
 vert(186, 84, 'ՆՐԱՆՑ ՀԵՏ', 'font-size:100px;font-weight:800;font-stretch:75%;line-height:1;letter-spacing:.01em') +
 f'<div class="t" style="right:72px;top:84px;width:262px;white-space:normal;font-size:21px;font-weight:400;line-height:1.5">Սենյակ, որտեղ այսօր խաղի անկյուն է, իսկ վաղը՝ դասերի սեղան։ Ինտերիեր, որը փոխվում է երեխայի հետ։</div>'
 f'<div class="t" style="right:72px;bottom:60px;font-size:26px;font-weight:700">Nish Design Studio</div></div>')
open(OUT + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Imperial+Script&family=Noto+Sans+Armenian:wdth,wght@62.5..100,100..900&family=Noto+Serif+Armenian:wdth,wght@62.5..100,300..700&display=swap"><style>' + CSS + '</style><main>' + V1 + V2 + V3 + V4 + V5 + '</main><script>document.fonts.ready.then(()=>{window.READY=true})</script></html>')
print('ok', OUT)
