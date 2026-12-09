# RS Wedding Design in the look of the owner's references (2026-11-29): a flowing script word over condensed serif capitals, small serif lines,
# nearly every post a photo, and ONE colour tint laid over every photo so the nine posts read as one page.
# Fonts: Armenian script = ArmAllegro (fonter.am, 1996, LICENCE UNKNOWN: fine for a client sample, must be cleared before it goes into Zarg);
#        serif = Noto Serif Armenian at 62.5 % width; Latin partners = Imperial Script + Noto Serif Display Condensed (Google Fonts, open licence).
# The form is taken from the references, not their design: own compositions, own words, own palette.
# Facts as in brands/rs_wedding.py; photos are free Unsplash stock (NOT the brand's work). TINT=green|warm picks the tint.
import os, sys, shutil
from PIL import Image
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
T = os.environ.get('TINT', 'green'); PH = L + 'photos/rs-wedding/'; OUT = L + 'brands/rs-wedding/script-' + T + '/'; D = OUT + 'x/set/'
#        dark field, ink on white, multiply layer, soft-light layer
PAL = dict(green=('#141C16', '#26382A', '#1F3A26', '#3C6B45'), warm=('#1C1612', '#3A2A1E', '#3A2A1E', '#A8824A'))[T]
DARK, INK, MUL, SOFT = PAL; WHITE = '#F6F3EC'
NAMES = ['photo-your-day', 'photo-table', 'photo-flowers-decor', 'photo-flowers', 'white-coffee', 'photo-furshet', 'photo-from-wedding', 'white-services', 'photo-follow']
if 'export' in sys.argv:
    os.makedirs(OUT + 'posts', exist_ok=True); s = Image.open(D + 'sheet/t_0.jpg')
    for i, n in enumerate(NAMES): s.crop(((i % 3) * 1080, (i // 3) * 1350, (i % 3 + 1) * 1080, (i // 3 + 1) * 1350)).save(f'{OUT}posts/{i+1:02d}-{n}.jpg', quality=92)
    s.resize((1620, 2025), Image.LANCZOS).save(OUT + 'rs-wedding-9.jpg', quality=88); sys.exit()
os.makedirs(D, exist_ok=True); shutil.copy(L + 'fonts/allegro.ttf', D)
for n in range(1, 11):
    im = Image.open(f'{PH}w{n}.jpg').convert('RGB'); r = min(1, 1600 / max(im.size)); im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS).save(f'{D}w{n}.jpg', quality=90)
src = Image.open(PH + 'logo-source.png').convert('L'); box = src.point(lambda v: 255 if v < 200 else 0).getbbox(); src = src.crop((box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6)); src = src.resize((src.width * 2, src.height * 2), Image.LANCZOS)
for kind, col in (('dark', INK), ('light', WHITE)):
    im = Image.new('RGBA', src.size, tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (0,)); im.putalpha(src.point(lambda v: 255 - v)); im.save(f'{D}logo-{kind}.png')
# ---- the tint: the same three layers over every photo (this is the recipe Aram must follow)
def tint(extra=''):
    return (f'<i class="t" style="background:{MUL};mix-blend-mode:multiply;opacity:.34"></i><i class="t" style="background:{SOFT};mix-blend-mode:soft-light;opacity:.5"></i>'
            f'<i class="t" style="background:linear-gradient(180deg,rgba(10,14,11,.34),rgba(10,14,11,.06) 30%,rgba(10,14,11,.10) 60%,rgba(10,14,11,.5))"></i>{extra}')
def frame(dark=True, left='Հարսանիք · Տոն'):
    c = WHITE if dark else INK
    return (f'<div class="lab" style="left:64px;top:56px;color:{c}">{left}</div><div class="lab" style="right:64px;top:56px;color:{c}">RS WEDDING</div>'
            f'<div class="lab" style="left:0;width:1080px;text-align:center;bottom:52px;color:{c};letter-spacing:.2em">@ RS_WEDDING_DESIGN</div>')
def photo(img, pos, body, shade=''):
    return f'<div class="p v8" style="background:{DARK};color:{WHITE}"><img class="bg" src="{img}.jpg" style="object-position:{pos}">' + tint(shade) + frame() + body + '</div>'
def white(body): return f'<div class="p v8" style="background:{WHITE};color:{INK}">' + frame(False) + body + '</div>'
def sc(t, st): return f'<div class="sc" style="{st}">{t}</div>'
def se(t, st): return f'<div class="se" style="{st}">{t}</div>'
def sm(t, st): return f'<div class="sm" style="{st}">{t}</div>'
def btn(t, st): return f'<div class="btn" style="{st}">{t}</div>'
POSTS = [
 photo('w6', '50% 100%', sc('Ձեր', 'left:110px;top:190px;font-size:250px') + se('ՕՐԸ', 'left:290px;top:360px;font-size:210px') + sm('մեր ձևավորմամբ', 'left:300px;top:570px;font-size:44px')),
 photo('w2', '50% 55%', se('ՍԵՂԱՆԻ', 'left:0;width:1080px;text-align:center;top:300px;font-size:190px') + sc('դեկոր', 'left:0;width:1080px;text-align:center;top:420px;font-size:240px')
       + sm('Ամեն մանրուք՝<br>ձեր տոնի համար', 'left:0;width:1080px;text-align:center;top:700px;font-size:40px') + btn('Գրել մեզ', 'left:420px;top:1010px;width:240px')),
 photo('w1', '50% 70%', sm('Ծաղիկներ<br>և դեկոր<br>ձեր', 'left:110px;top:560px;font-size:84px;line-height:1.02') + sc('տոնին', 'left:250px;top:770px;font-size:230px')),
 photo('w5', '50% 50%', sc('Ծաղիկներ', 'left:0;width:1080px;text-align:center;top:650px;font-size:270px') + sm('հարսի սենյակ · ֆոտոզոնա<br>պրեզիդիում', 'left:0;width:1080px;text-align:center;top:960px;font-size:40px')),
 white(sc('Նոր', 'left:150px;top:150px;font-size:230px') + se('ԾԱՌԱՅՈՒԹՅՈՒՆ', 'left:150px;top:330px;font-size:130px')
       + f'<div class="a" style="left:240px;top:500px;width:600px;height:420px;overflow:hidden"><img class="bg" src="w4.jpg" style="object-position:50% 45%">' + tint() + '</div>'
       + sc('թեյ և սուրճ', 'left:0;width:1080px;text-align:center;top:880px;font-size:210px') + se('ՁԵՐ ՄԻՋՈՑԱՌՄԱՆԸ', 'left:0;width:1080px;text-align:center;top:1100px;font-size:84px')),
 photo('w3', '50% 55%', sc('Ֆուրշետ', 'left:0;width:1080px;text-align:center;top:400px;font-size:280px') + sm('ձեր հյուրերի համար՝<br>ցանկացած միջոցառման', 'left:0;width:1080px;text-align:center;top:720px;font-size:42px')
       + btn('Գրել մեզ', 'left:420px;top:1010px;width:240px'), '<i class="t" style="background:rgba(10,14,11,.26)"></i>'),
 photo('w7', '50% 50%', se('ՀԱՐՍԱՆԻՔԻՑ', 'left:110px;top:430px;font-size:150px') + sc('մինչև', 'left:330px;top:520px;font-size:230px') + se('ԾՆՆԴՅԱՆ ՕՐ', 'left:110px;top:760px;font-size:150px')
       + sm('և այն ամենը,<br>ինչ դրանց միջև է', 'left:560px;top:940px;font-size:40px;text-decoration:underline;text-underline-offset:8px;text-decoration-thickness:1px')),
 white(se('ԵՐԵՔ<br>ԾԱՌԱՅՈՒԹՅՈՒՆ', 'left:120px;top:200px;font-size:104px;line-height:1.02')
       + f'<div class="a" style="left:380px;top:420px;width:580px;height:440px;border-radius:26px;overflow:hidden"><img class="bg" src="w8.jpg" style="object-position:50% 50%">' + tint() + '</div>'
       + sc('մեկ տեղում', 'left:90px;top:800px;font-size:220px') + sm('Դեկորներ<br>Ֆուրշետներ<br>Հարսանեկան պարագաներ', 'left:560px;top:1010px;font-size:38px')
       + '<img src="logo-dark.png" style="position:absolute;object-fit:contain;left:120px;top:1060px;width:250px;height:120px">'),
 photo('w9', '50% 60%', sc('Միացեք', 'left:0;width:1080px;text-align:center;top:420px;font-size:260px') + se('ՄԵՐ ԷՋԻՆ', 'left:0;width:1080px;text-align:center;top:660px;font-size:170px')
       + sm('գաղափարներ և աշխատանքի ընթացքը', 'left:0;width:1080px;text-align:center;top:860px;font-size:40px') + btn('Հետևել', 'left:420px;top:1010px;width:240px'), '<i class="t" style="background:rgba(10,14,11,.26)"></i>'),
]
CSS = ("@font-face{font-family:'allegro';src:url('allegro.ttf');unicode-range:U+0530-058F,U+FB13-FB17}"   # Armenian letters only: Latin script words fall through to Imperial Script
       "html,body{margin:0;background:#1b1b1b}main{zoom:1;display:grid;grid-template-columns:repeat(3,1080px);gap:0}"
       ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box}.p *{box-sizing:border-box;margin:0}.a{position:absolute}"
       ".v8 img.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;filter:saturate(.68) contrast(.95) brightness(.98)}.v8 i.t{position:absolute;inset:0;display:block}"
       ".v8 .sc{position:absolute;font-family:'allegro','Imperial Script',cursive;line-height:1;white-space:nowrap;font-weight:400}"
       ".v8 .se{position:absolute;font-family:'Noto Serif Armenian','Noto Serif Display',serif;font-stretch:62.5%;font-weight:600;line-height:1.0;letter-spacing:-.018em;white-space:nowrap}"
       ".v8 .sm{position:absolute;font-family:'Noto Serif Armenian','Noto Serif Display',serif;font-stretch:70%;font-weight:400;line-height:1.22}"
       ".v8 .lab{position:absolute;font-family:'Noto Serif Armenian','Noto Serif Display',serif;font-stretch:75%;font-size:22px;font-weight:500;letter-spacing:.12em;text-transform:uppercase}"
       ".v8 .btn{position:absolute;border:1.5px solid currentColor;text-align:center;padding:12px 0 14px;font-family:'Noto Sans Armenian',sans-serif;font-size:28px;font-weight:400;letter-spacing:.02em}")
open(D + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Imperial+Script&family=Noto+Sans+Armenian:wght@400;600&family=Noto+Serif+Display:wdth,wght@62.5..100,300..600&family=Noto+Serif+Armenian:wdth,wght@62.5..100,300..600&display=swap"><style>'
    + CSS + '</style><main>' + ''.join(POSTS) + "</main><script>window.DUR=1;window.render=()=>{};document.fonts.ready.then(()=>Promise.all([...document.fonts].map(f=>f.load().catch(()=>{})))).then(()=>Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))).then(()=>{window.READY=true})</script></html>")
print('ok', len(POSTS), T)
