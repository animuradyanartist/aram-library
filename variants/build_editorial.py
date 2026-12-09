# Package 6 "Editorial" (Նուրբ): 20 templates in one style, built as a SYSTEM (owner, 2026-11-29).
#   forms   7 photo (whole photo) + 6 inset (small photo on a field) + 7 simple (type only on a field)
#   type    one short script word (Armenian = ArmCoronet, English = Imperial Script) over condensed display-serif capitals
#           (Armenian = Noto Serif Armenian 62.5 %, English = Noto Serif Display 62.5 %); small lines 27 px; micro labels in the corners
#   grade   every photo goes through grade(): fixed target brightness -> -20 % colour, +8 % contrast -> 28 % towards the dark colour -> 30 % multiply
#   fields  deep, green, ivory only
# Owner's verdict 2026-11-29: this CALM scale is the one she wants ("շատ մեծ են տառերը, ավելի հանգիստ պետք ա լինի, սրա պես"; "ինձ դուր չի գալիս թեք գրվածը, թող ուղիղ լինի ու elegant").
# The louder try (huge one-word script, rotated, heavy capitals) is kept only for the record in build_editorial-bold.py / pk-editorial-bold.
# Sample copy is invented ("Օրինակ ստուդիա"), photos are the owner's library photos (p-numbers; none with children or brand names).
# ArmCoronet comes from fonter.am with an UNKNOWN licence: fine for samples, must be cleared before production.
import os, sys, shutil, math
from PIL import Image, ImageOps, ImageEnhance, ImageStat, ImageChops, ImageDraw, ImageFont
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
OUT = L + 'variants/pk-editorial/'; D = OUT + 'set/'; PH = L + 'photos/jpg/'
DEEP, GREEN, IVORY, PALE, INK, CAST = '#131C15', '#6C8C6C', '#F6F3EC', '#E9E4C6', '#23372B', '#1F3A28'
KINDS = ['photo'] * 7 + ['inset'] * 6 + ['simple'] * 7; DEEP2 = '#1C2A20'; BLACK = '#07100a'; FOLDER = 'templates'
G = os.environ.get('GROUP')   # GROUP=1..7 builds the package in one of the shared colour groups, into groups/g<N>/pk-editorial/
if G:                         # roles -> this package: dark = deep fields, ink and the photo cast; light = ivory; strong = the colour field; bright (or soft) = text on dark fields
    sys.path.insert(0, L + 'guide'); import colour_groups; from brand_colours import contrast
    R = colour_groups.group(int(G) - 1); DEEP = DEEP2 = INK = CAST = R['dark']; IVORY = R['light']; GREEN = R['strong']
    PALE = next((c for c in (R['bright'], R['soft']) if contrast(c, R['dark']) >= 4.5), R['light'])
    BLACK = '#%02x%02x%02x' % tuple(int(int(R['dark'][i:i + 2], 16) * .35) for i in (1, 3, 5)); OUT = L + f'groups/g{G}/pk-editorial/'; D = OUT + 'set/'; FOLDER = 'posts'
ORDER = [1, 8, 14, 10, 16, 2, 17, 3, 13, 4, 9, 19, 12, 20, 5, 15, 6, 11]   # the Instagram grid: forms never touch, neighbouring fields differ
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def grade(src, dst, target, cast=None, deep=None):
    cast = cast or CAST; deep = deep or BLACK
    # The automatic photo grade (version 2, 2026-11-29: the first one made photos flat and murky).
    # 1) gamma brings the average brightness to the target but keeps the whites white  2) a gentle S-curve deepens the blacks
    # 3) 14 % less colour  4) shadows and mid-tones take the brand's dark colour, highlights keep most of their own light
    im = Image.open(src).convert('RGB'); r = min(1, 1600 / max(im.size)); im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    mean = ImageStat.Stat(im.convert('L')).mean[0] / 255; g = max(.75, min(2.4, math.log(target) / math.log(max(.02, min(.98, mean)))))
    im = im.point(lambda v: int(255 * (v / 255) ** g + .5))
    im = im.point(lambda v: int(255 * (.5 - .5 * math.cos(math.pi * (v / 255))) * .55 + v * .45 + .5))
    import numpy as np                                                                   # 3b) only the cold colours (blue, violet) are muted: a blue sky must not fight the brand; skin, wood and whites stay warm
    hsv = np.asarray(im.convert('HSV')).astype(float); h = hsv[..., 0]                    # PIL hue 0..255: blue-violet is about 135..215
    import colorsys; ch = colorsys.rgb_to_hsv(*[v / 255 for v in rgb(cast)])[0] * 255   # a cold brand keeps its cold photos: nothing is muted then
    cold = np.clip(np.minimum(h - 120, 230 - h) / 18, 0, 1) * (0 if 120 < ch < 230 else 1); hsv[..., 1] *= 1 - .62 * cold
    im = Image.fromarray(hsv.astype('uint8'), mode='HSV').convert('RGB')
    im = ImageEnhance.Color(im).enhance(.86); Lm = im.convert('L'); c = rgb(cast); mid = '#%02x%02x%02x' % tuple(min(255, int(v * 2.0)) for v in c)
    toned = ImageOps.colorize(Lm, deep, '#f1f0e4', mid=mid); mask = Lm.point(lambda v: int(255 * min(1, .30 + (1 - v / 255) ** 1.1 * .50)))
    Image.composite(toned, im, mask).save(dst, quality=92)
if 'feed' in sys.argv:
    sys.path.insert(0, L + 'guide'); import glob; from feed_mockup import CSS as FC, BACK, GRID, REEL, TAG, NAV
    files = {int(os.path.basename(f)[:2]): os.path.basename(f) for f in glob.glob(OUT + FOLDER + '/*.jpg')}; os.makedirs(OUT + 'feed', exist_ok=True)
    open(OUT + 'feed/index.html', 'w').write('<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@400;600;700&display=swap"><style>' + FC + '</style><div class="ph"><div class="top"><span>10:53</span><span style="font-size:30px;letter-spacing:.2em">●●●</span></div><div class="bar">' + BACK + '<b>orinak.studio</b><span class="f">Հետևել</span></div><div class="tabs"><div>' + GRID + '</div><div>' + REEL + '</div><div>' + TAG + '</div></div><div class="g">' + ''.join(f'<img src="../{FOLDER}/{files[n]}">' for n in ORDER) + '</div><div class="nav">' + NAV + '</div><div class="home"></div></div>')
    open(OUT + 'feed/order.txt', 'w').write('\n'.join(files[n] for n in ORDER)); sys.exit()
if 'export' in sys.argv:
    T = OUT + FOLDER + '/'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); s = Image.open(D + 'sheet/t_0.jpg'); n = {}
    for i, k in enumerate(KINDS):
        n[k] = n.get(k, 0) + 1; s.crop(((i % 5) * 1080, (i // 5) * 1350, (i % 5 + 1) * 1080, (i // 5 + 1) * 1350)).save(f'{T}{i+1:02d}-{k}-{n[k]}.jpg', quality=92)
    small = s.resize((2700, 2700), Image.LANCZOS); small.save(OUT + 'set.jpg', quality=88)
    num = Image.new('RGB', (2700 + 60, 2700 + 4 * 70 + 20), '#1b1b1b'); d = ImageDraw.Draw(num); f = ImageFont.truetype(L + 'fonts/bebas.ttf', 54)
    for i in range(20):
        x, y = 12 + (i % 5) * 548, 70 + (i // 5) * 745; num.paste(small.crop(((i % 5) * 540, (i // 5) * 675, (i % 5 + 1) * 540, (i // 5 + 1) * 675)), (x, y)); d.text((x + 6, y - 60), str(i + 1), font=f, fill='white')
    num.save(OUT + 'set-numbered.jpg', quality=88); sys.exit()
os.makedirs(D + 'sheet', exist_ok=True); shutil.copy(L + 'fonts/coronet.ttf', D)
FULL = ['p11', 'p09', 'p18', 'p13', 'p10', 'p21', 'p24']; INS = ['p12', 'p19', 'p22', 'p18', 'p23', 'p02']
for n in FULL: grade(PH + n + '.jpg', D + n + '.jpg', .27)
for n in INS: grade(PH + n + '.jpg', D + n + '-i.jpg', .31)
SHADE = '<i class="t" style="background:linear-gradient(180deg,rgba(6,10,8,.42),rgba(6,10,8,0) 22%,rgba(6,10,8,0) 52%,rgba(6,10,8,.62))"></i>'
def frame(c, left='Օրինակ · ստուդիա'):
    return (f'<div class="lab" style="left:60px;top:54px;color:{c}">{left}</div><div class="lab" style="right:60px;top:54px;color:{c}">Օրինակ</div>'
            f'<div class="lab" style="left:0;width:1080px;text-align:center;bottom:50px;color:{c}">@ orinak.studio</div>')
def photo(img, pos, body, left='Օրինակ · ստուդիա'): return f'<div class="p v10" style="background:{DEEP};color:{IVORY}"><img class="bg" src="{img}.jpg" style="object-position:{pos}">' + SHADE + frame(IVORY, left) + body + '</div>'
def field(bg, fg, body, left='Օրինակ · ստուդիա'): return f'<div class="p v10" style="background:{bg};color:{fg}">' + frame(fg, left) + body + '</div>'
def sc(t, st): return f'<div class="sc" style="{st}">{t}</div>'
def se(t, st): return f'<div class="se" style="{st}">{t}</div>'
def sm(t, st): return f'<div class="sm" style="{st}">{t}</div>'
def bd(t, st): return f'<div class="bd" style="{st}">{t}</div>'
def btn(t, st): return f'<div class="btn" style="{st}">{t}</div>'
def line(st): return f'<div class="a" style="{st};height:1px;background:currentColor"></div>'
def inset(img, pos, st): return f'<div class="a" style="{st};overflow:hidden"><img class="bg" src="{img}-i.jpg" style="object-position:{pos}"></div>'
C = 'left:0;width:1080px;text-align:center;'; U = ';text-decoration:underline;text-underline-offset:7px;text-decoration-thickness:1px'
ROW = lambda n, t, y: (f'<div class="sm" style="left:120px;top:{y}px;font-size:27px;opacity:.75">{n}</div><div class="sm" style="left:200px;top:{y - 12}px;font-size:46px">{t}</div>'
                       f'<div class="a" style="left:120px;top:{y + 66}px;width:840px;height:1px;background:currentColor;opacity:.35"></div>')
POSTS = [
 # ---- photo
 photo('p11', '50% 40%', se('ՆՈՐ ՍԵԶՈՆ', 'left:84px;top:810px;font-size:136px') + sc('արդեն', 'left:440px;top:880px;font-size:220px') + sm('Նոր հավաքածուն<br>արդեն այստեղ է', 'left:90px;top:1110px;font-size:27px')),
 photo('p09', '50% 50%', se('ԱՄԵՆ', 'left:90px;top:290px;font-size:150px') + sc('մանրուք', 'left:230px;top:380px;font-size:210px') + sm('կարևոր է մեզ համար', 'left:96px;top:640px;font-size:27px' + U)),
 photo('p18', '50% 50%', sc('հանգիստ', C + 'top:790px;font-size:220px') + se('ՔԵԶ ՀԱՄԱՐ', C + 'top:1016px;font-size:76px;letter-spacing:.04em') + sm('մեկ ժամ միայն քոնը', C + 'top:1112px;font-size:27px')
       + btn('Գրել մեզ', 'left:445px;top:1182px;width:190px')),
 photo('p13', '50% 50%', sc('միասին', 'left:90px;top:190px;font-size:270px') + sm('ամեն քայլին՝<br>ձեր կողքին', 'left:560px;top:480px;font-size:27px')),
 photo('p10', '50% 50%', se('ՔՈ ՕՐԸ<br>ՔՈ ՌԻԹՄՈՎ', C + 'top:440px;font-size:124px;line-height:.98') + sc('հենց այսպես', C + 'top:700px;font-size:150px') + sm('Օրինակ ստուդիա · Երևան', C + 'top:900px;font-size:27px')),
 photo('p21', '50% 50%', sm('Երեկո<br>մեզ մոտ՝<br>քո', 'left:110px;top:540px;font-size:92px;line-height:1.04') + sc('սեղանին', 'left:210px;top:830px;font-size:230px')),
 photo('p24', '50% 30%', '<div class="a" style="inset:44px;border:1.2px solid rgba(246,243,236,.8)"></div>' + se('3 ԽՈՐՀՈՒՐԴ', C + 'top:860px;font-size:130px') + sc('քեզ համար', C + 'top:960px;font-size:190px')
       + sm('Թերթիր →', C + 'top:1190px;font-size:27px;letter-spacing:.2em;text-transform:uppercase'), 'Կարուսել · 1 / 5'),
 # ---- inset
 field(IVORY, INK, se('ՆՈՐ ԾԱՌԱՅՈՒԹՅՈՒՆ', 'left:140px;top:220px;font-size:86px') + inset('p12', '50% 55%', 'left:140px;top:360px;width:540px;height:430px')
       + sc('այսօր', 'left:450px;top:720px;font-size:210px') + sm('Հիմա նաև՝<br>ձեր միջոցառմանը', 'left:140px;top:950px;font-size:27px') + btn('Գրել մեզ', 'left:140px;top:1070px;width:190px')),
 field(IVORY, INK, se('ՄԻԱՑԻՐ', 'left:140px;top:230px;font-size:104px') + inset('p19', '50% 50%', 'left:400px;top:400px;width:540px;height:420px;border-radius:22px')
       + sc('մեր էջին', 'left:130px;top:770px;font-size:200px') + sm('Նորություններ<br>և աշխատանքի ընթացքը', 'left:560px;top:1000px;font-size:27px') + btn('Հետևել', 'left:560px;top:1120px;width:190px')),
 field(GREEN, IVORY, sm('Ուզում ես', 'left:330px;top:300px;font-size:60px') + sc('նորը', 'left:120px;top:330px;font-size:300px') + inset('p22', '50% 60%', 'left:120px;top:600px;width:840px;height:330px')
       + sm('Գրիր մեզ, և կպատմենք՝<br>ինչից սկսել', 'right:120px;top:980px;font-size:27px;text-align:right' + U)),
 field(IVORY, INK, se('ՓՈՔՐ ՄԱՆՐՈՒՔՆԵՐ', C + 'top:290px;font-size:64px;letter-spacing:.03em') + sc('մեծ տարբերություն', C + 'top:350px;font-size:130px')
       + inset('p18', '50% 55%', 'left:390px;top:560px;width:300px;height:360px') + btn('Կարդալ ավելին', 'left:420px;top:990px;width:240px')),
 field(IVORY, INK, sc('կանգ', 'left:150px;top:150px;font-size:230px') + se('ԱՌ ՄԻ ՊԱՀ', 'left:170px;top:370px;font-size:124px') + inset('p23', '40% 50%', 'left:200px;top:530px;width:560px;height:400px')
       + sm('→', 'left:140px;top:940px;font-size:44px') + sc('և վայելիր', 'left:330px;top:900px;font-size:170px') + bd('ՀԱՆԳԻՍՏԸ', 'left:170px;top:1070px;font-size:92px')),
 field(DEEP, IVORY, se('ՊԵՏՔ ՉԷ', 'left:120px;top:400px;font-size:150px') + sc('շտապել', 'left:270px;top:500px;font-size:230px') + sm('ԼԱՎ ԲԱՆԵՐԸ ԺԱՄԱՆԱԿ ԵՆ ՈՒԶՈՒՄ', 'left:126px;top:760px;font-size:22px;letter-spacing:.2em')
       + inset('p12', '50% 60%', 'left:600px;top:850px;width:360px;height:330px')),
 # ---- simple
 field(DEEP2, PALE, sm('առաջին այցից մինչև վերջինը', C + 'top:330px;font-size:23px;letter-spacing:.28em;text-transform:uppercase') + se('ԱՄԵՆ', C + 'top:430px;font-size:170px')
       + sc('օրվա համար', C + 'top:560px;font-size:210px') + '<div class="pill" style="left:330px;top:850px;width:420px">Օրինակ ստուդիա</div>' + sm('Փոքր ուշադրություն,<br>որ մեծ տարբերություն է տալիս', C + 'top:1040px;font-size:27px')),
 field(GREEN, IVORY, sm('Երեք ծառայություն՝<br>մեկ տեղում', 'left:120px;top:190px;font-size:27px') + ROW('01', 'Խորհրդատվություն', 400) + ROW('02', 'Ձևավորում', 520) + ROW('03', 'Ուղեկցում մինչև վերջ', 640)
       + se('ՄԵԿ ՏԵՂՈՒՄ', 'left:64px;top:990px;font-size:180px;letter-spacing:-.01em'), '01 — 03'),
 field(IVORY, INK, se('ՁԵՐ ՕՐԸ', C + 'top:470px;font-size:170px;letter-spacing:.01em') + sc('մեր ձեռքով', C + 'top:630px;font-size:210px')
       + sm('Օրինակ ստուդիա', C + 'top:900px;font-size:25px;letter-spacing:.2em;text-transform:uppercase') + line('left:490px;top:970px;width:100px')),
 field(IVORY, INK, sm('Ամեն օր', 'left:120px;top:380px;font-size:130px;line-height:1') + bd('մի փոքր', 'left:120px;top:566px;font-size:140px') + sc('ավելի լավ', 'left:330px;top:726px;font-size:220px')
       + sm('Լավ սովորությունը չի աղմկում։<br>Այն պարզապես կրկնվում է ամեն օր։', 'left:120px;top:980px;font-size:30px;font-weight:600')),
 field(IVORY, INK, sm('ԽՈՐՀՈՒՐԴ', C + 'top:380px;font-size:26px;letter-spacing:.3em') + sc('պարզ', C + 'top:430px;font-size:330px') + se('ՈՐ ՏԱԼԻՍ Է<br>ԻՍԿԱԿԱՆ ԱՐԴՅՈՒՆՔ', 'left:500px;top:770px;font-size:54px;line-height:1.05;letter-spacing:.02em')
       + sm('Սկսիր մեկ փոքր քայլից և կրկնիր այն ամեն օր։<br>Մնացածը կգա ժամանակի հետ։', C + 'top:1000px;font-size:27px')),
 field(GREEN, IVORY, sc('շնորհակալ եմ', 'left:110px;top:300px;font-size:190px') + sm('Ամեն ինչ եղավ ճիշտ այնպես,<br>ինչպես պատկերացնում էի։<br>Հանգիստ, գեղեցիկ և ժամանակին։', 'left:120px;top:560px;font-size:50px;line-height:1.3')
       + line('left:120px;top:880px;width:120px') + sm('ՕՐԻՆԱԿ ԿԱՐԾԻՔ', 'left:120px;top:910px;font-size:22px;letter-spacing:.22em'), 'Կարծիք'),
 field(DEEP, PALE, sm('ԲԱՑ ԵՆՔ', C + 'top:360px;font-size:24px;letter-spacing:.3em') + se('10:00 — 20:00', C + 'top:460px;font-size:146px') + sc('ամեն օր', C + 'top:600px;font-size:210px')
       + line('left:490px;top:900px;width:100px') + sm('Օրինակ հասցե 12 · Երևան', C + 'top:940px;font-size:27px'), 'Աշխատանքային ժամեր'),
]
assert len(POSTS) == 20
CSS = ("@font-face{font-family:'coronet';src:url('coronet.ttf');unicode-range:U+0530-058F,U+FB13-FB17}html,body{margin:0;background:#1b1b1b}main{zoom:1;display:grid;grid-template-columns:repeat(5,1080px);gap:0}"
       ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box}.p *{box-sizing:border-box;margin:0}.a{position:absolute}"
       ".v10 img.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}.v10 i.t{position:absolute;inset:0;display:block}"
       ".v10 .sc{position:absolute;font-family:'coronet','Imperial Script',cursive;line-height:1;white-space:nowrap;font-weight:400;word-spacing:.28em;letter-spacing:-.012em}"
       ".v10 .se{position:absolute;font-family:'Noto Serif Display','Noto Serif Armenian',serif;font-stretch:62.5%;font-weight:500;line-height:.94;letter-spacing:-.005em;white-space:nowrap}"
       ".v10 .sm{position:absolute;font-family:'Noto Serif Armenian','Noto Serif Display',serif;font-stretch:75%;font-weight:400;line-height:1.28;letter-spacing:.01em}"
       ".v10 .bd{position:absolute;font-family:'Noto Sans Armenian',sans-serif;font-weight:700;line-height:1;letter-spacing:-.01em;white-space:nowrap}"
       ".v10 .lab{position:absolute;font-family:'Noto Serif Display','Noto Serif Armenian',serif;font-stretch:80%;font-size:19px;font-weight:500;letter-spacing:.16em;text-transform:uppercase}"
       ".v10 .btn{position:absolute;border:1.2px solid currentColor;text-align:center;padding:9px 0 11px;font-family:'Noto Sans Armenian',sans-serif;font-size:22px;font-weight:400;letter-spacing:.03em}"
       ".v10 .pill{position:absolute;border:1.2px solid currentColor;border-radius:999px;text-align:center;padding:10px 0 12px;font-family:'Noto Serif Display','Noto Serif Armenian',serif;font-stretch:80%;font-size:20px;letter-spacing:.18em;text-transform:uppercase}")
open(D + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Imperial+Script&family=Noto+Sans+Armenian:wght@400;600;700&family=Noto+Serif+Display:wdth,wght@62.5..100,300..600&family=Noto+Serif+Armenian:wdth,wght@62.5..100,300..600&display=swap"><style>'
    + CSS + '</style><main>' + ''.join(POSTS) + "</main><script>document.fonts.ready.then(()=>{window.READY=true})</script></html>")
print('ok', len(POSTS))
