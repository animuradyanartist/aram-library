# Nish Design Studio, week of 7-13 Dec 2026, VERSION D (9 Dec 2026): version C after FIVE independent judges (feed stranger, typographer, photo editor,
# fact and language checker, art director). Version C is kept untouched in brands/nish/week-2026-12-07-c (judges' small copies in its judge/ folder).
# What the judges found in C and what changed here:
#   - toning made the renders muddy                         -> tone only behind the text (top) and a short strip at the bottom
#   - small caps lines unreadable at feed size (22 px)      -> the hook under the headline is 38 px, footers 26 px, call to action is a pill
#   - the "ceiling" tick sat at vase height (a false drawing) -> slide 3 now uses own2, where the line really runs from the ceiling edge to the floor
#   - slide 2 said "see it in 3D" and showed nothing        -> the render sits on the slide as an inset with corner marks
#   - Armenian: question mark moved to the year; «աշխատանքները»; «Որպեսզի…»; «Հատակից մինչև առաստաղ պահարանները պլանավորեք նախապես»; ԵՐԵՎԱՆ typed in capitals
#     (CSS uppercase turns «և» into «ԵՒ»)
#   - Friday: "Handover day" on a 3D render of a bedroom tells the reader a real flat was handed over. The picture here is a LAYOUT ONLY:
#     it must not be published until the studio's photo of a completed living room and the community name replace the render.
#   python nish_week1_d.py     then, from ~/lemo-opuscar:   node <this folder>/nish_week1_d_shot.mjs [folder]
import os, shutil
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; OUT = L + 'brands/nish/week-2026-12-07-d/'; os.makedirs(OUT, exist_ok=True)
for n in ('own2', 'own3', 'own4'): shutil.copy(L + f'photos/nish/own/{n}.jpg', OUT + n + '.jpg')
W, WAL, CREAM = '#FFFFFF', '#5A3A27', '#F3E7D6'
BR = '46,26,15'
TA = '30,24,21'
CSS = ("html,body{margin:0;background:#1b1b1b}main{display:grid;grid-template-columns:repeat(4,1080px);gap:0}"
 ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box;font-family:'Noto Sans Armenian',sans-serif;color:#fff;background:#333}.p *{box-sizing:border-box;margin:0}"
 ".a,.t{position:absolute}.t{white-space:nowrap}.c{left:0;width:1080px;text-align:center}.p img{position:absolute;object-fit:cover;display:block}"
 ".h{font-family:'Noto Serif Armenian',serif;font-stretch:88%;font-weight:400;line-height:1.13;letter-spacing:-.012em}.h i,.it{font-style:italic}"
 ".lab{font-size:26px;font-weight:600;letter-spacing:.14em;text-transform:uppercase}"
 ".sub{font-size:38px;font-weight:500;letter-spacing:.005em}")
def photo(src, top=.7, bot=.6, mid=.03, extra='', th=44, bh=26, k=BR):
    return (f'<img src="{src}.jpg" style="left:0;top:0;width:1080px;height:1350px;{extra}">'
     f'<div class="a" style="left:0;top:0;width:1080px;height:1350px;background:rgba({k},{mid})"></div>'
     f'<div class="a" style="left:0;top:0;width:1080px;height:1350px;background:linear-gradient(180deg,rgba({k},{top}) 0%,rgba({k},{top * .78}) {th * .55}%,rgba({k},0) {th}%)"></div>'
     f'<div class="a" style="left:0;top:0;width:1080px;height:1350px;background:linear-gradient(0deg,rgba({k},{bot}) 0%,rgba({k},0) {bh}%)"></div>')
def ln(x, y, w, h=1.8, c=W, o=.9): return f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{c};opacity:{o}"></div>'
def brand(c=W, y=74): return f'<div class="t c" style="top:{y}px;font-family:\'Noto Serif Armenian\',serif;font-weight:500;font-size:27px;letter-spacing:.22em;color:{c}">NISH DESIGN STUDIO</div>'
def foot(c=W, l='', r=''):
    return ((f'<div class="t lab" style="left:76px;top:1232px;color:{c}">{l}</div>' if l else '') + (f'<div class="t lab" style="right:76px;top:1232px;color:{c}">{r}</div>' if r else ''))
def corner(x, y, dx, dy, c, s=46):  # an L mark at (x,y) opening towards dx,dy
    return ln(x if dx > 0 else x - s, y, s, c=c) + ln(x, y if dy > 0 else y - s, 1.8, s, c=c)
# Wed 9 Dec · carousel 1: the question as the hook
C1 = ('<div class="p">' + photo('own3', top=.80, th=46) + brand() +
 '<div class="t h c" style="top:150px;font-size:82px">Բանալիները <i>2027-ի՞ն</i><br>եք ստանում</div>'
 '<div class="t sub c" style="top:352px">Նախ որոշեք այս երկուսը</div>'
 + foot(l='1 / 3', r='Թերթեք →') + '</div>')
# carousel 2: flat walnut, the render shown as an inset (the "3D" the slide speaks about)
IX, IY, IW, IH = 110, 190, 860, 500
C2 = (f'<div class="p" style="background:{WAL};color:{CREAM}">' + brand(CREAM) +
 f'<img src="own2.jpg" style="left:{IX}px;top:{IY}px;width:{IW}px;height:{IH}px;object-position:50% 62%">'
 + corner(IX - 22, IY - 22, 1, 1, CREAM) + corner(IX + IW + 22, IY - 22, -1, 1, CREAM) + corner(IX - 22, IY + IH + 22, 1, -1, CREAM) + corner(IX + IW + 22, IY + IH + 22, -1, -1, CREAM) +
 f'<div class="t lab c" style="top:784px;font-size:24px">Առաջինը</div>'
 f'<div class="t h c" style="top:842px;font-size:60px;line-height:1.18">Տեսեք ձեր տունը 3D-ով՝<br><i>նախքան</i> աշխատանքները սկսելը</div>'
 f'<div class="t c" style="top:1034px;font-size:30px;font-weight:400">Որպեսզի վերանորոգման ժամանակ անակնկալներ չլինեն։</div>'
 + foot(CREAM, l='2 / 3', r='Թերթեք →') + '</div>')
# carousel 3: the room from the front, with a dimension line that really runs from the ceiling edge to the floor
DX, DT, DB = 1004, 208, 1062
C3 = ('<div class="p">' + photo('own2', top=.84, th=44, bh=24) + brand(y=150) +
 '<div class="t lab c" style="top:208px;font-size:24px">Երկրորդը</div>'
 '<div class="t h c" style="top:252px;font-size:60px;line-height:1.15">Հատակից մինչև առաստաղ<br>պահարանները<br><i>պլանավորեք նախապես</i></div>'
 + ln(DX, DT, 1.8, DB - DT) + ln(DX - 17, DT, 36, 1.8) + ln(DX - 17, DB, 36, 1.8) +
 f'<div class="t lab" style="right:{1080 - DX + 30}px;top:{DB - 15}px;font-size:22px">հատակ</div>'
 '<div class="t c" style="top:1212px"><span style="display:inline-block;border:1.8px solid #fff;border-radius:999px;padding:12px 44px 16px;font-size:32px;font-weight:600;letter-spacing:.04em">Գրեք մեզ</span></div>'
 + foot(l='3 / 3') + '</div>')
# Fri 11 Dec · picture: handover day. LAYOUT ONLY until the real photo and the community name arrive.
P3 = ('<div class="p">' + photo('own4', top=.62, bot=.62, mid=.0, th=40, bh=24, k=TA, extra='object-position:50% 60%') + brand() +
 '<div class="t h" style="left:76px;top:168px;font-size:88px;line-height:1.1">Հանձնման<br><i>օրը</i></div>'
 + foot(l='Ինտերիերի դիզայն', r='ԵՐԵՎԱՆ') + '</div>')
open(OUT + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wdth,wght@62.5..100,100..900&family=Noto+Serif+Armenian:wdth,wght@62.5..100,300..700&display=swap"><style>' + CSS + '</style><main>' + C1 + C2 + C3 + P3 + '</main><script>document.fonts.ready.then(()=>{window.READY=true})</script></html>')
print('ok', OUT)
