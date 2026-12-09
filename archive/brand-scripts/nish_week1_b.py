# Nish Design Studio, week of 7 Dec 2026, VERSION B (owner, 8 Dec 2026: "follow the plan exactly, better designs, like the strongest on Pinterest").
# Version A (nish_week1.py, Clean line / Bebas) is kept untouched in brands/nish/week-2026-12-07/.
# Plan = tab "Niche Design Studio" of the collected artifact (the owner says it is this page's plan, only the link there is wrong):
#   1 picture "A room that grows with them" · 2 carousel "Getting your keys in 2027? Decide these first" (3D before work starts; floor-to-ceiling storage early) · 3 picture "Handover day".
# Look, from Pinterest references read 8 Dec 2026: whole render with a light veil, condensed serif capitals with one script word, small quiet lines, hairlines, micro labels.
# Fonts as in the "Editorial" package: Noto Serif Armenian 62.5 % + ArmCoronet (licence of ArmCoronet still UNKNOWN: clear before real publishing).
# Photos: the studio's own three renders (photos/nish/own), all of ONE bedroom with a desk. None is a kids' room or a handed-over flat: posts 1 and 3 need the right photo from the client.
#   python nish_week1_b.py     then, from ~/lemo-opuscar:   node <this folder>/nish_week1_b_shot.mjs [folder]
import os, shutil
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; OUT = L + 'brands/nish/week-2026-12-07-b/'; os.makedirs(OUT, exist_ok=True)
DEEP, WAL, TAU, IV, PALE = '#1A1410', '#4A3324', '#B9A891', '#F4EFE7', '#E6D9C4'
for k, n in (('a', 'own3'), ('b', 'own2'), ('c', 'own1')): shutil.copy(L + f'photos/nish/own/{n}.jpg', OUT + k + '.jpg')
shutil.copy(L + 'fonts/coronet.ttf', OUT)
CSS = ("@font-face{font-family:'coronet';src:url('coronet.ttf')}html,body{margin:0;background:#1b1b1b}main{display:grid;grid-template-columns:repeat(5,1080px);gap:0}"
 ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box}.p *{box-sizing:border-box;margin:0}.a{position:absolute}.p img{position:absolute;object-fit:cover;display:block}"
 ".sc{position:absolute;font-family:'coronet',cursive;line-height:1;white-space:nowrap;font-weight:400;word-spacing:.06em}"
 ".se{position:absolute;font-family:'Noto Serif Armenian',serif;font-stretch:62.5%;font-weight:500;line-height:1.06;letter-spacing:.005em;white-space:nowrap;text-transform:uppercase}"
 ".sm{position:absolute;font-family:'Noto Serif Armenian',serif;font-stretch:75%;font-weight:400;font-size:34px;line-height:1.36;letter-spacing:.01em}"
 ".lab{position:absolute;font-family:'Noto Serif Armenian',serif;font-stretch:80%;font-size:20px;font-weight:500;letter-spacing:.18em;text-transform:uppercase;white-space:nowrap}"
 ".num{position:absolute;font-family:'Noto Serif Armenian',serif;font-stretch:62.5%;font-weight:300;line-height:1}"
 ".btn{position:absolute;border:1.3px solid currentColor;text-align:center;padding:14px 0 17px;font-family:'Noto Serif Armenian',serif;font-stretch:80%;font-size:22px;letter-spacing:.16em;text-transform:uppercase}")
def hl(x, y, w, c, h=1.3): return f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{c}"></div>'
def corners(c, a='NISH DESIGN STUDIO', b='', y=64): return f'<div class="lab" style="left:72px;top:{y}px;color:{c}">{a}</div>' + (f'<div class="lab" style="right:72px;top:{y}px;color:{c}">{b}</div>' if b else '')
P1 = (f'<div class="p" style="background:{DEEP};color:{IV}"><img src="c.jpg" style="left:0;top:0;width:1080px;height:1350px"><div class="a" style="left:0;top:0;width:1080px;height:1350px;background:rgba(26,20,16,.36)"></div>'
 + corners(IV, b='Ինտերիերի դիզայն') + hl(72, 104, 936, 'rgba(244,239,231,.55)') +
 f'<div class="se" data-fit="800" style="left:72px;top:770px;font-size:112px">Սենյակ, որը<br>մեծանում է</div>'
 f'<div class="sc" style="left:300px;top:985px;font-size:150px;color:{PALE}">նրանց հետ</div>'
 + hl(72, 1232, 936, 'rgba(244,239,231,.55)') + f'<div class="lab" style="left:72px;top:1256px">Գաղափարից մինչև ավարտ</div><div class="lab" style="right:72px;top:1256px">Երևան</div></div>')
C1 = (f'<div class="p" style="background:{IV};color:{DEEP}">' + corners(DEEP, b='01 / 03') + hl(72, 104, 936, DEEP) +
 f'<div class="se" data-fit="936" style="left:72px;top:150px;font-size:104px">Բանալիները ստանո՞ւմ եք<br>2027-ին</div>'
 f'<div class="sc" style="left:420px;top:330px;font-size:128px;color:{WAL}">նախ որոշեք սա</div>'
 f'<img src="b.jpg" style="left:0;top:520px;width:1080px;height:830px;object-position:50% 58%">'
 f'<div class="lab" style="left:72px;top:1262px;color:{IV}">Նախագծի վիզուալիզացիա</div><div class="lab" style="right:72px;top:1262px;color:{IV}">Թերթեք →</div></div>')
C2 = (f'<div class="p" style="background:{DEEP};color:{IV}">' + corners(IV, b='02 / 03') + hl(72, 104, 936, 'rgba(244,239,231,.5)') +
 f'<div class="num" style="left:66px;top:150px;font-size:230px;color:{TAU}">01</div>'
 f'<div class="se" data-fit="936" style="left:72px;top:440px;font-size:104px">Տեսեք ձեր տունը<br>3D-ով</div>'
 f'<div class="sc" style="left:300px;top:610px;font-size:128px;color:{PALE}">նախքան սկսելը</div>'
 f'<div class="sm" style="left:72px;top:860px;width:430px;color:{PALE}">Ամեն սենյակ երևում է վիզուալիզացիայով՝ մինչև աշխատանքների սկիզբը։</div>'
 f'<img src="a.jpg" style="left:540px;top:800px;width:468px;height:478px;object-position:40% 60%"><div class="lab" style="left:72px;top:1256px;color:{TAU}">Վիզուալիզացիա</div></div>')
C3 = (f'<div class="p" style="background:{TAU};color:{DEEP}">' + corners(DEEP, b='03 / 03') + hl(72, 104, 936, DEEP) +
 f'<div class="num" style="left:66px;top:150px;font-size:230px;color:{IV}">02</div>'
 f'<div class="se" data-fit="936" style="left:72px;top:440px;font-size:104px">Պահարանները՝<br>հատակից առաստաղ</div>'
 f'<div class="sc" style="left:330px;top:610px;font-size:128px;color:{WAL}">պլանավորեք շուտ</div>'
 f'<div class="sm" style="left:72px;top:860px;width:430px">Պահեստավորման տեղը որոշվում է նախագծում, ոչ թե վերանորոգումից հետո։</div>'
 f'<img src="c.jpg" style="left:540px;top:800px;width:468px;height:478px;object-position:80% 78%"><div class="btn" style="left:72px;top:1210px;width:280px">Գրել մեզ</div></div>')
P3 = (f'<div class="p" style="background:{DEEP};color:{IV}"><img src="a.jpg" style="left:0;top:0;width:1080px;height:1350px"><div class="a" style="left:0;top:0;width:1080px;height:1350px;background:rgba(26,20,16,.34)"></div>'
 + corners(IV, b='Ինտերիերի դիզայն') +
 f'<div class="a" style="left:230px;top:400px;width:620px;height:580px;border:1.6px solid {IV}"></div>'
 f'<div class="se" style="left:0;width:1080px;text-align:center;top:520px;font-size:124px">Հանձնման</div>'
 f'<div class="sc" style="left:0;width:1080px;text-align:center;top:622px;font-size:170px;color:{PALE}">օրը</div>'
 f'<div class="lab" style="left:0;width:1080px;text-align:center;top:894px">Ննջասենյակ</div>'
 + hl(72, 1232, 936, 'rgba(244,239,231,.55)') + f'<div class="lab" style="left:72px;top:1256px">Գաղափարից մինչև ավարտ</div><div class="lab" style="right:72px;top:1256px">Երևան</div></div>')
FIT = ("<script>document.fonts.ready.then(()=>{document.querySelectorAll('[data-fit]').forEach(h=>{const lim=+h.dataset.fit;const r=document.createRange();r.selectNodeContents(h);let fs=parseFloat(getComputedStyle(h).fontSize);"
 "while(r.getBoundingClientRect().width>lim&&fs>50){fs-=2;h.style.fontSize=fs+'px'}h.dataset.fs=fs});window.READY=true})</script>")
open(OUT + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+Armenian:wdth,wght@62.5..100,300..600&display=swap"><style>' + CSS + '</style><main>' + P1 + C1 + C2 + C3 + P3 + '</main>' + FIT + '</html>')
print('ok', OUT)
