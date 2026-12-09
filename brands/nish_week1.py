# Nish Design Studio (instagram.com/nish.design.studio): week of 7 Dec 2026, three posts in Armenian = 5 pictures 1080x1350.
# Same system as the 9-post example (nish.py): Clean line package, Bebas Neue headlines, Noto Sans Armenian text, the same colours.
# Facts only from the studio's own captions and bio (read 7 Dec 2026): "Հանգիստն սկսվում է ճիշտ միջավայրից" (25 Feb 2025), first stage = measuring the flat (26 Feb 2025),
# full drawings save from surprise costs and "we'll figure it out on site" (3 Nov 2026), style + functionality for kitchens (29 Jan 2024), free quote (bio).
# PHOTOS: P1 and P3 use Unsplash stock as stand-ins. Real posts must carry the studio's own renders: set NISH_BED / NISH_KIT (and *_POS) and run again.
#   python nish_week1.py      then, from a folder with playwright-core:   node <this folder>/nish_week1_shot.mjs
import os, shutil
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; OUT = L + 'brands/nish/week-2026-12-07/'; os.makedirs(OUT, exist_ok=True)
D, LI, SO, ST, BR = '#141414', '#F5F1EA', '#DAD2C6', '#8A6F58', '#C8B69B'
PH = dict(a=L + 'photos/nish/own/own3.jpg', b=L + 'photos/nish/own/own2.jpg', c=L + 'photos/nish/own/own1.jpg')   # the studio's own renders, sent by the owner on 7 Dec 2026
shutil.copy(L + 'variants/pk-clean-line/set/bebas.ttf', OUT)
for k, p in PH.items(): shutil.copy(p, OUT + k + '.jpg')
CSS = ("@font-face{font-family:'bebas';src:url('bebas.ttf')}html,body{margin:0;background:#1b1b1b}main{display:grid;grid-template-columns:repeat(5,1080px);gap:0}"
 ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box;font-family:'Noto Sans Armenian',system-ui,sans-serif}"
 ".p *{box-sizing:border-box;margin:0}.a{position:absolute}.p img{position:absolute;object-fit:cover;display:block}"
 ".tag{position:absolute;left:72px;top:64px;font-size:30px;font-weight:700;letter-spacing:.04em}"
 ".cta{position:absolute;display:inline-block;padding:22px 44px 26px;border-radius:999px;font-size:38px;font-weight:800}"
 ".sw{position:absolute;font-size:34px;font-weight:800}h1{font-family:'bebas';font-weight:400;line-height:1.00;position:absolute;letter-spacing:.01em;white-space:nowrap}"
 ".b{position:absolute;font-size:40px;font-weight:600;line-height:1.35}.num{font-family:'bebas';position:absolute;line-height:.8}")
def star(x, y, s, c): return f'<div class="a" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;transform:rotate(12deg)">' + ''.join(f'<div style="position:absolute;left:41%;top:0;width:18%;height:100%;border-radius:999px;background:{c};transform:rotate({r}deg)"></div>' for r in (0, 60, 120)) + '</div>'
def ticks(x, y, w, c, h=44): return f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:repeating-linear-gradient(90deg,{c} 0 4px,transparent 4px 24px)"></div>'
P1 = (f'<div class="p" style="background:{D};color:{LI}"><img src="a.jpg" style="left:0;top:0;width:1080px;height:1350px">'
 f'<div class="a" style="left:0;top:0;width:1080px;height:1350px;background:rgba(20,20,20,.46)"></div>'
 f'<div class="b" style="left:0;width:1080px;text-align:center;top:372px;font-size:34px;font-weight:800;letter-spacing:.14em">NISH DESIGN STUDIO</div>'

 f'<h1 data-fit="936" style="left:0;width:1080px;text-align:center;top:452px;font-size:250px">Օրը սկսվում է<br><span style="color:{BR}">այստեղ</span></h1>'
 f'<div class="b" style="left:90px;width:900px;text-align:center;top:1010px;font-size:38px">Հանգիստը սկսվում է ճիշտ միջավայրից</div>'
 f'<div class="cta" style="left:340px;width:400px;text-align:center;top:1110px;border-radius:0;background:{LI};color:{D}">Գրել մեզ</div></div>')
C1 = (f'<div class="p" style="background:{D};color:{LI}"><div class="tag">ՆԱԽԱԳԻԾ · 1 / 3</div>'
 f'<h1 data-fit="936" style="left:72px;top:150px;font-size:200px"><span style="color:{BR}">Նախ<span style="margin:0 .13em 0 -.05em">՝</span>նախագիծ,</span><br>հետո<span style="margin:0 .13em 0 -.05em">՝</span>վերանորոգում</h1>'
 f'<img src="b.jpg" style="left:0;top:470px;width:1080px;height:880px;object-position:50% 62%">'
 f'<div class="b" style="left:72px;top:1232px;font-size:30px;font-weight:700;padding:12px 22px 14px;background:{D};color:{LI}">Նախագծի վիզուալիզացիա</div>'
 f'<div class="b" style="right:72px;top:1232px;font-size:30px;font-weight:800;padding:12px 22px 14px;background:{LI};color:{D}">Թերթեք →</div></div>')
C2 = (f'<div class="p" style="background:{LI};color:{D}"><div class="tag">ՆԱԽԱԳԻԾ · 2 / 3</div>'
 f'<div class="num" style="left:60px;top:230px;font-size:420px;color:{ST}">1</div><h1 data-fit="936" style="left:72px;top:610px;font-size:180px">Չափագրում</h1>'
 f'<div class="b" style="left:72px;top:816px;width:900px">Առաջին փուլը բնակարանի չափագրումն է։ Դա ճշգրիտ նախագծի հիմքն է։</div>'
 + ticks(72, 1190, 936, D) + f'<div class="a" style="left:72px;top:1234px;width:936px;height:4px;background:{D}"></div></div>')
C3 = (f'<div class="p" style="background:{ST};color:{LI}"><div class="tag">ՆԱԽԱԳԻԾ · 3 / 3</div>'
 f'<div class="num" style="left:60px;top:230px;font-size:420px;color:{D}">2</div><h1 data-fit="936" style="left:72px;top:610px;font-size:180px">Լրիվ գծագրեր</h1>'
 f'<div class="b" style="left:72px;top:816px;width:850px">Լրիվ գծագրերով նախագիծը ձեզ ազատում է անակնկալ ծախսերից և «տեղում կորոշենք»-ից։</div>'
 f'<div class="b" style="left:72px;bottom:190px;font-size:34px;font-weight:700">Գնի հաշվարկն անվճար է</div>'
 f'<div class="cta" style="left:72px;bottom:72px;background:{LI};color:{D}">Գրել մեզ</div></div>')
P3 = (f'<div class="p" style="background:{LI};color:{D}"><img src="c.jpg" style="left:72px;top:72px;width:936px;height:760px;object-position:50% 72%">'
 f'<h1 data-fit="936" style="left:72px;top:862px;font-size:170px;line-height:1.02">Ամեն մանրուք<br><span style="color:{ST}">մտածված</span></h1><div class="a" style="left:72px;top:1222px;width:936px;height:4px;background:{D}"></div>'
 f'<div class="b" style="left:72px;top:1240px;font-size:32px;width:936px;font-weight:700">Nish Design Studio<span style="float:right">Ինտերիերի դիզայն</span></div></div>')
FIT = ("<script>document.fonts.ready.then(()=>{document.querySelectorAll('h1[data-fit]').forEach(h=>{const lim=+h.dataset.fit;const r=document.createRange();r.selectNodeContents(h);let fs=parseFloat(getComputedStyle(h).fontSize);"
 "const c=h.style.textAlign==='center';const w=()=>{if(!c)return r.getBoundingClientRect().width;let m=0;for(const q of r.getClientRects())m=Math.max(m,q.width);return m};while(w()>lim&&fs>60){fs-=2;h.style.fontSize=fs+'px'}h.dataset.fs=fs});window.READY=true})</script>")
open(OUT + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@400;600;700;800&display=swap"><style>' + CSS + '</style><main>' + P1 + C1 + C2 + C3 + P3 + '</main>' + FIT + '</html>')
print('ok', OUT)
