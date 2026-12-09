# Nish Design Studio, week of 7-13 Dec 2026, VERSION C (9 Dec 2026). Owner: "by Nish's plan, what is today's post? prepare Wednesday's and Friday's".
# Only posts 2 and 3 of the plan: Wed 9 Dec carousel "Getting your keys in 2027? Decide these first" (3D before work starts; floor-to-ceiling storage early)
# and Fri 11 Dec picture "Handover day". Versions A (week-2026-12-07), B (-b) and the five looks of post 1 (dec7-refs, dec7-refs-2) are kept untouched.
# Look: the rules that held up on Ket e2 (skills/aram-posts section 4), in Nish's own colours: render is the hero in its own colour, edges toned,
# one centred serif at medium size with one slanted word, small spaced caps, carousel ground changes photo -> flat walnut -> photo with a shape.
# The shape on slide 3 is an architect's dimension line (ceiling to floor), because the slide is about floor-to-ceiling storage.
# Walnut and cream are read from the studio's own renders; no logo file, the name is set in type.
# Photos: own2, own3 (warm renders) for the carousel, own4 (the render the owner sent) for Friday. All show ONE bedroom with a desk:
# Friday's plan asks for the living room of a COMPLETED flat with the community name. That photo and name are still missing.
#   python nish_week1_c.py     then, from ~/lemo-opuscar:   node <this folder>/nish_week1_c_shot.mjs [folder]
import os, shutil
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; OUT = L + 'brands/nish/week-2026-12-07-c/'; os.makedirs(OUT, exist_ok=True)
for n in ('own2', 'own3', 'own4'): shutil.copy(L + f'photos/nish/own/{n}.jpg', OUT + n + '.jpg')
W, WAL, CREAM = '#FFFFFF', '#4A2E1F', '#F3E7D6'
BR = '52,30,18'    # warm brown edge tone for the warm renders
TA = '34,27,23'    # neutral dark taupe for the cool render own4
CSS = ("html,body{margin:0;background:#1b1b1b}main{display:grid;grid-template-columns:repeat(4,1080px);gap:0}"
 ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box;font-family:'Noto Sans Armenian',sans-serif;color:#fff;background:#333}.p *{box-sizing:border-box;margin:0}"
 ".a,.t{position:absolute}.t{white-space:nowrap}.c{left:0;width:1080px;text-align:center}.p img{position:absolute;object-fit:cover;display:block}"
 ".h{font-family:'Noto Serif Armenian',serif;font-stretch:88%;font-weight:400;line-height:1.13;letter-spacing:-.012em}.h i,.it{font-style:italic}"
 ".lab{font-size:22px;font-weight:600;letter-spacing:.16em;text-transform:uppercase}")
def photo(src, top=.62, bot=.66, mid=.10, extra='', th=46, bh=40, k=BR):
    return (f'<img src="{src}.jpg" style="left:0;top:0;width:1080px;height:1350px;{extra}">'
     f'<div class="a" style="left:0;top:0;width:1080px;height:1350px;background:rgba({k},{mid})"></div>'
     f'<div class="a" style="left:0;top:0;width:1080px;height:1350px;background:linear-gradient(180deg,rgba({k},{top}) 0%,rgba({k},0) {th}%)"></div>'
     f'<div class="a" style="left:0;top:0;width:1080px;height:1350px;background:linear-gradient(0deg,rgba({k},{bot}) 0%,rgba({k},0) {bh}%)"></div>')
def ln(x, y, w, h=1.6, c=W, o=.8): return f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{c};opacity:{o}"></div>'
def brand(c=W): return f'<div class="t c" style="top:74px;font-family:\'Noto Serif Armenian\',serif;font-weight:500;font-size:26px;letter-spacing:.22em;color:{c}">NISH DESIGN STUDIO</div>'
def foot(c=W, l='Ինտերիերի դիզայն', r='Երևան'):
    return (f'<div class="t lab" style="left:76px;top:1238px;font-size:21px;color:{c}">{l}</div><div class="t lab" style="right:76px;top:1238px;font-size:21px;color:{c}">{r}</div>')
# Wed 9 Dec · carousel 1: the question as the hook
C1 = ('<div class="p">' + photo('own2', top=.80, bot=.70, mid=.06, th=50, bh=34) + brand() +
 '<div class="t h c" style="top:180px;font-size:78px">Բանալիները ստանո՞ւմ եք<br><i>2027-ին</i></div>'
 '<div class="t lab c" style="top:404px;font-size:24px">Նախ որոշեք այս երկուսը</div>'
 + foot(l='1 / 3', r='Թերթեք →') + '</div>')
# carousel 2: flat walnut, text only
C2 = (f'<div class="p" style="background:{WAL};color:{CREAM}">' + brand(CREAM) +
 f'<div class="t lab c" style="top:356px;font-size:24px">Առաջինը</div>'
 f'<div class="t h c" style="top:428px;font-size:92px;line-height:1.14">Տեսեք ձեր տունը<br>3D-ով՝ <i>նախքան</i><br><i>աշխատանքը սկսելը</i></div>'
 + ln(490, 806, 100, c=CREAM, o=.7) +
 f'<div class="t h c it" style="top:850px;font-size:46px;line-height:1.28">Որ վերանորոգման ժամանակ<br>անակնկալներ չլինեն։</div>' + foot(CREAM, l='2 / 3', r='Թերթեք →') + '</div>')
# carousel 3: render + a dimension line from ceiling to floor
DX = 84
C3 = ('<div class="p">' + photo('own3', top=.86, bot=.74, mid=.16, th=56, bh=36) + brand() +
 '<div class="t lab c" style="top:176px;font-size:24px">Երկրորդը</div>'
 '<div class="t h c" style="top:230px;font-size:78px">Պահարաններ՝<br>հատակից առաստաղ</div>'
 '<div class="t h c it" style="top:424px;font-size:52px">պլանավորեք շուտ</div>'
 + ln(DX, 590, 1.8, 520, o=.9) + ln(DX - 16, 590, 34, 1.8, o=.9) + ln(DX - 16, 1110, 34, 1.8, o=.9) +
 f'<div class="t lab" style="left:{DX + 30}px;top:578px;font-size:19px">առաստաղ</div><div class="t lab" style="left:{DX + 30}px;top:1098px;font-size:19px">հատակ</div>'
 + foot(l='3 / 3', r='Գրեք մեզ') + '</div>')
# Fri 11 Dec · picture: handover day
P3 = ('<div class="p">' + photo('own4', top=.78, bot=.72, mid=.10, th=50, bh=32, k=TA, extra='object-position:50% 60%') + brand() +
 '<div class="t lab c" style="top:176px;font-size:24px">Մեր նախագծերից</div>'
 '<div class="t h c" style="top:232px;font-size:104px">Հանձնման <i>օրը</i></div>'
 + foot() + '</div>')
open(OUT + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wdth,wght@62.5..100,100..900&family=Noto+Serif+Armenian:wdth,wght@62.5..100,300..700&display=swap"><style>' + CSS + '</style><main>' + C1 + C2 + C3 + P3 + '</main><script>document.fonts.ready.then(()=>{window.READY=true})</script></html>')
print('ok', OUT)
