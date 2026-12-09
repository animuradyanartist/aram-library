# Nish Design Studio: the post of 7 Dec 2026 from the plan, as ONE static picture in FIVE design variants (owner, 8 Dec 2026: "one static post, make 5 variants, follow the plan of the 7th").
# Plan (tab "Niche Design Studio" of the collected artifact, which the owner says is this page's plan): Post 1, Monday 7 December, picture, "A room that grows with them",
#   one picture with the headline on it. Armenian headline: «Սենյակ, որը մեծանում է նրանց հետ». Nothing else is claimed on the picture.
# Look = version B (nish_week1_b.py): whole render or a clean field, condensed serif capitals + one script word, micro labels, hairlines. Earlier versions are kept untouched.
# Photos: the studio's own three renders (photos/nish/own), one bedroom with a desk. The plan asks for a finished kids' room: swap the photo when the client sends one.
#   python nish_dec7_five.py     then, from ~/lemo-opuscar:   node <this folder>/nish_dec7_five_shot.mjs [folder]
import os, shutil
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; OUT = L + 'brands/nish/dec7-five/'; os.makedirs(OUT, exist_ok=True)
DEEP, WAL, TAU, IV, PALE = '#1A1410', '#4A3324', '#B9A891', '#F4EFE7', '#E6D9C4'
for k, n in (('a', 'own3'), ('b', 'own2'), ('c', 'own1')): shutil.copy(L + f'photos/nish/own/{n}.jpg', OUT + k + '.jpg')
shutil.copy(L + 'fonts/coronet.ttf', OUT)
CSS = ("@font-face{font-family:'coronet';src:url('coronet.ttf')}html,body{margin:0;background:#1b1b1b}main{display:grid;grid-template-columns:repeat(5,1080px);gap:0}"
 ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box}.p *{box-sizing:border-box;margin:0}.a{position:absolute}.p img{position:absolute;object-fit:cover;display:block}"
 ".sc{position:absolute;font-family:'coronet',cursive;line-height:1;white-space:nowrap;font-weight:400;word-spacing:.06em}"
 ".se{position:absolute;font-family:'Noto Serif Armenian',serif;font-stretch:62.5%;font-weight:500;line-height:1.06;letter-spacing:.005em;white-space:nowrap;text-transform:uppercase}"
 ".lab{position:absolute;font-family:'Noto Serif Armenian',serif;font-stretch:80%;font-size:20px;font-weight:500;letter-spacing:.18em;text-transform:uppercase;white-space:nowrap}")
LINE = 'rgba(244,239,231,.55)'
def hl(x, y, w, c, h=1.3): return f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{c}"></div>'
def top(c, line): return f'<div class="lab" style="left:72px;top:64px;color:{c}">NISH DESIGN STUDIO</div><div class="lab" style="right:72px;top:64px;color:{c}">Ինտերիերի դիզայն</div>' + hl(72, 104, 936, line)
def bot(c, line): return hl(72, 1232, 936, line) + f'<div class="lab" style="left:72px;top:1256px;color:{c}">Գաղափարից մինչև ավարտ</div><div class="lab" style="right:72px;top:1256px;color:{c}">Երևան</div>'
def veil(v): return f'<div class="a" style="left:0;top:0;width:1080px;height:1350px;background:rgba(26,20,16,{v})"></div>'
# 1 · whole render, headline low on the left
V1 = (f'<div class="p" style="background:{DEEP};color:{IV}"><img src="c.jpg" style="left:0;top:0;width:1080px;height:1350px">' + veil(.36) + top(IV, LINE) +
 f'<div class="se" style="left:72px;top:770px;font-size:112px">Սենյակ, որը<br>մեծանում է</div><div class="sc" style="left:300px;top:985px;font-size:150px;color:{PALE}">նրանց հետ</div>' + bot(IV, LINE) + '</div>')
# 2 · whole render, headline inside a hairline frame in the middle
V2 = (f'<div class="p" style="background:{DEEP};color:{IV}"><img src="a.jpg" style="left:0;top:0;width:1080px;height:1350px">' + veil(.40) + top(IV, LINE) +
 f'<div class="a" style="left:190px;top:370px;width:700px;height:600px;border:1.6px solid {IV}"></div>'
 f'<div class="se" style="left:0;width:1080px;text-align:center;top:470px;font-size:104px">Սենյակ, որը<br>մեծանում է</div>'
 f'<div class="sc" style="left:0;width:1080px;text-align:center;top:712px;font-size:150px;color:{PALE}">նրանց հետ</div>' + bot(IV, LINE) + '</div>')
# 3 · ivory field above, render below
V3 = (f'<div class="p" style="background:{IV};color:{DEEP}">' + top(DEEP, DEEP) +
 f'<div class="se" style="left:72px;top:160px;font-size:118px">Սենյակ, որը<br>մեծանում է</div><div class="sc" style="left:470px;top:372px;font-size:150px;color:{WAL}">նրանց հետ</div>'
 f'<img src="b.jpg" style="left:0;top:570px;width:1080px;height:780px;object-position:50% 60%">' '</div>')
# 4 · deep field, render as a large inset, the script word crossing its edge
V4 = (f'<div class="p" style="background:{DEEP};color:{IV}">' + top(IV, LINE) +
 f'<img src="a.jpg" style="left:330px;top:170px;width:678px;height:690px;object-position:35% 62%">'
 f'<div class="se" style="left:72px;top:815px;font-size:118px">Սենյակ, որը<br>մեծանում է</div><div class="sc" style="left:480px;top:1010px;font-size:150px;color:{TAU}">նրանց հետ</div>'
 f'<div class="lab" style="left:72px;top:170px;color:{TAU};writing-mode:vertical-rl;transform:rotate(180deg);height:690px;text-align:right">Ննջասենյակ · Վիզուալիզացիա</div>' + bot(IV, LINE) + '</div>')
# 5 · taupe field, tall render on the left, type stacked on the right
V5 = (f'<div class="p" style="background:{TAU};color:{DEEP}">' + top(DEEP, DEEP) +
 f'<img src="c.jpg" style="left:72px;top:170px;width:470px;height:1010px;object-position:22% 50%">'
 f'<div class="se" style="left:590px;top:440px;font-size:78px;line-height:1.1">Սենյակ,<br>որը<br>մեծանում է</div><div class="sc" style="left:590px;top:735px;font-size:118px;color:{IV}">նրանց հետ</div>'
 + hl(590, 900, 418, DEEP) + f'<div class="lab" style="left:590px;top:924px">Ննջասենյակ</div>' + bot(DEEP, DEEP) + '</div>')
open(OUT + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+Armenian:wdth,wght@62.5..100,300..600&display=swap"><style>' + CSS + '</style><main>' + V1 + V2 + V3 + V4 + V5 + '</main><script>document.fonts.ready.then(()=>{window.READY=true})</script></html>')
print('ok', OUT)
