# RS Wedding Design, second attempt at the owner's reference look (2026-11-29). The first (rs_wedding_script.py) was rejected as cheap:
# hazy, washed photos; an old, clumsy Armenian script; text too big and crowded. This one changes all three:
#   photos  - dark, deep, editorial stock (m1..m11), graded darker with a green cast instead of a milky veil;
#   type    - the script is always English (Imperial Script) and thin; capitals are a high-contrast condensed display serif
#             (Noto Serif Display for English, Noto Serif Armenian for Armenian); Armenian carries the small lines;
#   scale   - headline groups are small against the photo, small lines are really small, most of the photo stays free.
# English wording comes from the brand's own bio ("From weddings to birthdays and everything in between"). Facts as in rs_wedding.py.
# Photos are free Unsplash stock, NOT the brand's work.
import os, sys
from PIL import Image
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
PH = L + 'photos/rs-wedding/'; OUT = L + 'brands/rs-wedding/script2/'; D = OUT + 'x/set/'
DARK, INK, WHITE, CAST = '#0F1511', '#22342A', '#F5F2EA', '#1F3A28'
NAMES = ['photo-wedding-design', 'photo-from-weddings', 'photo-your-day', 'photo-decor', 'white-tea-coffee', 'photo-furshet', 'photo-details', 'white-services', 'photo-follow']
if 'export' in sys.argv:
    os.makedirs(OUT + 'posts', exist_ok=True); s = Image.open(D + 'sheet/t_0.jpg')
    for i, n in enumerate(NAMES): s.crop(((i % 3) * 1080, (i // 3) * 1350, (i % 3 + 1) * 1080, (i // 3 + 1) * 1350)).save(f'{OUT}posts/{i+1:02d}-{n}.jpg', quality=93)
    s.resize((1620, 2025), Image.LANCZOS).save(OUT + 'rs-wedding-9.jpg', quality=90); sys.exit()
os.makedirs(D + 'sheet', exist_ok=True)
for n in [f'm{i}' for i in range(1, 12)] + ['w4']:
    im = Image.open(f'{PH}{n}.jpg').convert('RGB'); r = min(1, 1600 / max(im.size)); im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS).save(f'{D}{n}.jpg', quality=92)
src = Image.open(PH + 'logo-source.png').convert('L'); box = src.point(lambda v: 255 if v < 200 else 0).getbbox(); src = src.crop((box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6)); src = src.resize((src.width * 2, src.height * 2), Image.LANCZOS)
im = Image.new('RGBA', src.size, tuple(int(INK[i:i + 2], 16) for i in (1, 3, 5)) + (0,)); im.putalpha(src.point(lambda v: 255 - v)); im.save(D + 'logo-dark.png')
# ---- the grade, identical on every photo: 1) darker, a little less colour  2) the brand's dark green as COLOUR (cast)  3) the same green multiplied  4) soft top/bottom shade
def grade(k=1.0):
    return (f'<i class="t" style="background:{CAST};mix-blend-mode:color;opacity:{.22 * k:.2f}"></i><i class="t" style="background:{CAST};mix-blend-mode:multiply;opacity:{.30 * k:.2f}"></i>'
            '<i class="t" style="background:linear-gradient(180deg,rgba(6,10,8,.42),rgba(6,10,8,0) 22%,rgba(6,10,8,0) 70%,rgba(6,10,8,.5))"></i>')
def frame(c):
    return (f'<div class="lab" style="left:60px;top:54px;color:{c}">Wedding · Events</div><div class="lab" style="right:60px;top:54px;color:{c}">RS Wedding</div>'
            f'<div class="lab" style="left:0;width:1080px;text-align:center;bottom:50px;color:{c}">@ rs_wedding_design</div>')
def photo(img, pos, body, k=1.0): return f'<div class="p v9" style="background:{DARK};color:{WHITE}"><img class="bg" src="{img}.jpg" style="object-position:{pos}">' + grade(k) + frame(WHITE) + body + '</div>'
def white(body): return f'<div class="p v9" style="background:{WHITE};color:{INK}">' + frame(INK) + body + '</div>'
def sc(t, st): return f'<div class="sc" style="{st}">{t}</div>'
def se(t, st): return f'<div class="se" style="{st}">{t}</div>'
def sm(t, st): return f'<div class="sm" style="{st}">{t}</div>'
def btn(t, st): return f'<div class="btn" style="{st}">{t}</div>'
def inset(img, pos, st): return f'<div class="a" style="{st};overflow:hidden"><img class="bg" src="{img}.jpg" style="object-position:{pos}">' + grade(.8) + '</div>'
C = 'left:0;width:1080px;text-align:center;'
POSTS = [
 photo('m5', '50% 40%', se('WEDDING', 'left:84px;top:830px;font-size:150px') + sc('design', 'left:330px;top:880px;font-size:230px')
       + sm('Հարսանեկան դեկոր<br>և ձևավորում', 'left:90px;top:1110px;font-size:27px')),
 photo('m1', '40% 50%', se('FROM WEDDINGS<br>TO BIRTHDAYS', C + 'top:440px;font-size:118px;line-height:.9') + sc('and everything in between', C + 'top:650px;font-size:92px')
       + sm('Հարսանիքից մինչև ծննդյան օր', C + 'top:800px;font-size:27px') + btn('Գրել մեզ', 'left:445px;top:900px;width:190px')),
 photo('m9', '50% 50%', sc('Your', 'left:80px;top:520px;font-size:230px') + se('DAY', 'left:250px;top:660px;font-size:170px') + sm('մեր<br>ձևավորմամբ', 'left:452px;top:742px;font-size:27px')),
 photo('m6', '50% 50%', sc('Decor', 'left:70px;top:150px;font-size:330px') + sm('ծաղիկներ · ֆոտոզոնա<br>հարսի սենյակ · պրեզիդիում', 'left:560px;top:470px;font-size:27px')),
 white(sc('New', 'left:170px;top:210px;font-size:210px') + se('SERVICE', 'left:300px;top:330px;font-size:120px') + inset('w4', '50% 45%', 'left:300px;top:500px;width:480px;height:400px')
       + sc('tea &amp; coffee', 'left:380px;top:850px;font-size:170px') + sm('Թեյ և սուրճ՝<br>ձեր միջոցառմանը', 'left:300px;top:960px;font-size:27px') + btn('Գրել մեզ', 'left:300px;top:1090px;width:190px')),
 photo('m2', '50% 55%', sc('Furshet', C + 'top:150px;font-size:250px') + se('ՁԵՐ ՀՅՈՒՐԵՐԻՆ', C + 'top:390px;font-size:76px;letter-spacing:.04em')
       + sm('ցանկացած միջոցառման համար', C + 'top:490px;font-size:27px')),
 photo('m4', '50% 50%', se('EVERY', 'left:90px;top:300px;font-size:150px') + sc('detail', 'left:250px;top:350px;font-size:240px')
       + sm('Ամեն մանրուք՝<br>ձեր տոնի համար', 'left:96px;top:590px;font-size:27px;text-decoration:underline;text-underline-offset:7px;text-decoration-thickness:1px'), 1.0),
 white(se('THREE<br>SERVICES', 'left:140px;top:230px;font-size:96px;line-height:.92') + inset('m7', '50% 60%', 'left:400px;top:440px;width:520px;height:400px;border-radius:22px')
       + sc('one place', 'left:110px;top:780px;font-size:200px') + sm('Դեկորներ<br>Ֆուրշետներ<br>Հարսանեկան պարագաներ', 'left:560px;top:1010px;font-size:27px')
       + '<img src="logo-dark.png" style="position:absolute;object-fit:contain;left:140px;top:1040px;width:200px;height:96px">'),
 photo('m10', '50% 50%', sc('Follow', C + 'top:790px;font-size:230px') + se('OUR PAGE', C + 'top:990px;font-size:96px;letter-spacing:.02em')
       + sm('գաղափարներ և աշխատանքի ընթացքը', C + 'top:1110px;font-size:27px') + btn('Հետևել', 'left:445px;top:1180px;width:190px'), 1.0),
]
CSS = ("html,body{margin:0;background:#1b1b1b}main{zoom:1;display:grid;grid-template-columns:repeat(3,1080px);gap:0}"
       ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box}.p *{box-sizing:border-box;margin:0}.a{position:absolute}"
       ".v9 img.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;filter:saturate(.82) contrast(1.06) brightness(.9)}.v9 i.t{position:absolute;inset:0;display:block}"
       ".v9 .sc{position:absolute;font-family:'Imperial Script',cursive;line-height:1;white-space:nowrap;font-weight:400}"
       ".v9 .se{position:absolute;font-family:'Noto Serif Display','Noto Serif Armenian',serif;font-stretch:62.5%;font-weight:500;line-height:.94;letter-spacing:-.005em;white-space:nowrap}"
       ".v9 .sm{position:absolute;font-family:'Noto Serif Armenian','Noto Serif Display',serif;font-stretch:75%;font-weight:400;line-height:1.28;letter-spacing:.01em}"
       ".v9 .lab{position:absolute;font-family:'Noto Serif Display',serif;font-stretch:80%;font-size:19px;font-weight:500;letter-spacing:.16em;text-transform:uppercase}"
       ".v9 .btn{position:absolute;border:1.2px solid currentColor;text-align:center;padding:9px 0 11px;font-family:'Noto Sans Armenian',sans-serif;font-size:22px;font-weight:400;letter-spacing:.03em}")
open(D + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Imperial+Script&family=Noto+Sans+Armenian:wght@400;600&family=Noto+Serif+Display:wdth,wght@62.5..100,300..600&family=Noto+Serif+Armenian:wdth,wght@62.5..100,300..600&display=swap"><style>'
    + CSS + '</style><main>' + ''.join(POSTS) + "</main><script>document.fonts.ready.then(()=>{window.READY=true})</script></html>")
print('ok', len(POSTS))
