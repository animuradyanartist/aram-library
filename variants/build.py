# Four package variants built only from the library: illustration packs, the character photos, the owner's Armenian fonts.
# Each variant = one folder with index.html holding six 1080x1350 posts (hero, simple, carousel cover, carousel step, offer, closing),
# shown as a 3x2 sheet. All brands and texts are SAMPLES.
import os, re, shutil, json, sys
from PIL import Image
L = '/Users/animuradyan/project/Zarg-video/aram-library/'; V = L + 'variants/'
def svg(pack, name, ink=None, extra=''):
    s = open(f'{L}illustrations/{pack}/svg/{name}.svg').read()
    if ink: s = re.sub(r'--ink:#[0-9A-Fa-f]{6}', '--ink:' + ink, s, 1)
    m = re.search(r'style="([^"]*)"', extra)
    if m: return s.replace('<svg ', '<svg class="il" ', 1).replace('style="', 'style="' + m.group(1) + ';', 1)
    return s.replace('<svg ', f'<svg class="il" {extra} ', 1)
FIT = """<script>window.DUR=1;window.render=()=>{};
function fitAll(){document.querySelectorAll('.p').forEach(function(p){var pr=p.getBoundingClientRect(),k=1080/pr.width;
p.querySelectorAll('h1,.b,.num,.tab,.chip,.cta,.mono,.tag,.sw').forEach(function(el){if(el.dataset.bleed!==undefined)return;var lim=+(el.dataset.r||1024),fs=parseFloat(getComputedStyle(el).fontSize),n=0;
function right(){var r=document.createRange();r.selectNodeContents(el);return (r.getBoundingClientRect().right-pr.left)*k}
while(right()>lim&&n<45){fs*=.965;el.style.fontSize=fs+'px';n++}if(n)el.dataset.fitted=n})})}
document.fonts.ready.then(()=>Promise.all([...document.fonts].map(f=>f.load().catch(()=>{})))).then(()=>Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))).then(()=>{fitAll();window.READY=true})</script>"""
# A very faint giant letter behind the content of a few posts (owner, 2026-11-28: "light pattern, on 2 posts per set, very light").
# It takes the post's own text colour at low opacity, so it stays tone-on-tone in any brand colours. Our own device: the package's headline font.
def pattern(post, font, ch='Ա', k=0, op=.05):
    x, y, size, rot = [(-150, -330, 1900, -8), (250, -420, 2100, 9)][k % 2]
    el = f'<div class="pat" style="position:absolute;left:{x}px;top:{y}px;font-family:{font};font-size:{size}px;line-height:1;font-weight:800;color:currentColor;opacity:{op};transform:rotate({rot}deg);white-space:nowrap;pointer-events:none">{ch}</div>'
    i = post.index('>') + 1; return post[:i] + el + post[i:]
def page(vid, fonts, css, posts, note, cols=3, zoom=.5, pat=None):
    if pat: posts = [pattern(p, pat[0], k=pat[1].index(i)) if i in pat[1] else p for i, p in enumerate(posts)]
    d = V + vid; os.makedirs(d, exist_ok=True)
    for f in fonts: shutil.copy(f'{L}fonts/{f}.ttf', d)
    # English partner per Armenian headline font (owner, 2026-11-28): the Armenian file is kept, its Latin letters come from the closest match.
    #   olive   -> Train One (same double line; olive's own thin Latin is switched off by unicode-range)
    #   artsakh -> Squada One at 122 % (artsakh has no Latin at all); bebas and bahamas carry matching Latin themselves
    RANGE = {'olive': ';unicode-range:U+0020-0040,U+005B-0060,U+007B-00BF,U+0530-058F,U+2010-2027,U+FB13-FB17'}
    ff = ''.join(f"@font-face{{font-family:'{f}';src:url('{f}.ttf'){RANGE.get(f, '')}}}" for f in fonts)
    if 'artsakh' in fonts: ff += "@font-face{font-family:'artsakh-en';src:url(https://fonts.gstatic.com/s/squadaone/v20/BCasqZ8XsOrx4mcOk6Mtaac2WRJnDgo.woff2) format('woff2');size-adjust:122%}"
    base = '''html,body{margin:0;background:#1b1b1b}main{zoom:ZOOM;display:grid;grid-template-columns:repeat(COLS,1080px);gap:0}
.p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box;font-family:'Noto Sans Armenian',system-ui,sans-serif}
.p *{box-sizing:border-box;margin:0}.a{position:absolute}.il{position:absolute;display:block}
.tag{position:absolute;left:72px;top:64px;font-size:30px;font-weight:700;letter-spacing:.04em}
.pg{position:absolute;right:72px;top:64px;font-size:30px;font-weight:700}
.cta{position:absolute;display:inline-block;padding:22px 44px 26px;border-radius:999px;font-size:38px;font-weight:800}
.sw{position:absolute;right:72px;bottom:64px;font-size:34px;font-weight:800}'''
    base = base.replace('ZOOM', str(zoom)).replace('COLS', str(cols))
    def _lh(m):
        if 'data-deco' in m.group(0) or 'data-bleed' in m.group(0): return m.group(0)
        return re.sub(r'line-height:([0-9.]+)', lambda q: 'line-height:%.2f' % (float(q.group(1)) + (.07 if float(q.group(1)) < 1.12 else 0)), m.group(0), 1)
    posts = [re.sub(r'<h1[^>]*>', _lh, p) for p in posts]   # headline lines: not touching, not far apart; the middle value (owner, 2026-11-28 and 11-29)
    html = ('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@400;600;700;800&family=Train+One&display=swap">'
            f'<style>{ff}{base}{css}</style><main>{"".join(posts)}</main>'
            + FIT + '</html>')
    open(d + '/index.html', 'w').write(html); json.dump(note, open(d + '/variant.json', 'w'), ensure_ascii=False, indent=1)

# ---------- 1. Playful retro: Pack E + ArmBahamas ----------
G, O, PK, PE, CR, BL, K = '#027963', '#FE5417', '#FDAAB8', '#FEA665', '#FBE9D5', '#0B9BDA', '#111111'
c1 = f'''.v1 h1{{font-family:'bahamas';font-weight:400;line-height:1.10;position:absolute}} .v1 .b{{position:absolute;font-size:40px;font-weight:600;line-height:1.35}}
.v1 .num{{font-family:'bebas';position:absolute;line-height:.8}}'''
e = lambda n, **k: svg('hf-e', n, extra='style="left:%dpx;top:%dpx;width:%dpx;height:%dpx"' % (k['x'], k['y'], k['w'], k['w']))
p1 = [
 f'<div class="p v1" style="background:{G};color:{CR}"><div class="tag">ՆՈՐ ՀԱՄ</div>{e("coffee-hug",x=150,y=150,w=780)}<h1 style="left:72px;bottom:150px;font-size:118px">Դդմով լատեն<br>արդեն այստեղ է</h1><div class="b" style="left:72px;bottom:72px">Միայն այս աշնանը</div></div>',
 f'<div class="p v1" style="background:{PK};color:{K}"><h1 style="left:72px;top:330px;font-size:150px">Լավ օրը<br>սկսվում է<br>լավ սուրճից</h1>{e("coffee-run",x=560,y=830,w=470)}<div class="b" style="left:72px;bottom:72px">Բաց ենք ամեն օր 8:00-ից</div></div>',
 f'<div class="p v1" style="background:{PE};color:{K}"><div class="tag">ԿԱՐՈՒՍԵԼ · 1 / 5</div><div class="num" style="left:66px;top:170px;font-size:420px;color:{CR}">5</div><h1 style="left:72px;top:540px;font-size:100px">բան, որ<br>չգիտեիր<br>սուրճի մասին</h1>{e("cup-read",x=640,y=900,w=400)}<div class="sw" style="right:auto;left:72px">Թերթիր →</div></div>',
 f'<div class="p v1" style="background:{CR};color:{K}"><div class="tag">ԿԱՐՈՒՍԵԼ · 2 / 5</div><div class="num" style="left:66px;top:190px;font-size:300px;color:{O}">01</div><h1 style="left:72px;top:500px;font-size:104px">Սուրճի հատիկը<br>պտղի կորիզ է</h1><div class="b" style="left:72px;top:760px;width:560px">Սուրճի ծառը տալիս է կարմիր պտուղ, իսկ հատիկը դրա կորիզն է։</div>{e("croissant",x=560,y=850,w=470)}</div>',
 f'<div class="p v1" style="background:{O};color:{CR}"><div class="tag">ԱՌԱՋԱՐԿ</div><div class="num" style="left:60px;top:200px;font-size:470px">−20%</div><h1 style="left:72px;top:640px;font-size:96px">երկրորդ բաժակին,<br>մինչև կիրակի</h1>{e("discount",x=590,y=820,w=460)}<div class="cta" style="left:72px;bottom:72px;background:{CR};color:{K}">Արի հյուր</div></div>',
 f'<div class="p v1" style="background:{BL};color:{CR}">{e("high-five",x=170,y=110,w=740)}<h1 style="left:72px;bottom:210px;font-size:124px">Բարի գալուստ<br>ամեն առավոտ</h1><div class="b" style="left:72px;bottom:72px">Օրինակ սրճարան · Երևան</div></div>']
page('v1-playful', ['bahamas', 'bebas'], c1, p1, dict(name='Խաղային', pack='Ե', fonts='ArmBahamas + Bebas Neue', colours=[G, O, PK, PE, CR, BL, K]))

# ---------- 2. Clean line: Pack A hands + Bebas ----------
MI, CO, IN, C2, SU = '#A9DCD9', '#FF5A3C', '#33235C', '#F8F0E8', '#FFC86B'
c2 = f'''.v2 h1{{font-family:'bebas';font-weight:400;line-height:1.00;position:absolute;letter-spacing:.01em}} .v2 .b{{position:absolute;font-size:40px;font-weight:600;line-height:1.35}}
.v2 .num{{font-family:'bebas';position:absolute;line-height:.8}}'''
def a(n, x, y, w, ink=IN, acc=None):
    s = open(f'{L}illustrations/hf-a/svg/{n}.svg').read(); s = re.sub(r'--ink:#[0-9A-Fa-f]{6}', '--ink:' + ink, s, 1)
    if acc: s = re.sub(r'--accent:#[0-9A-Fa-f]{6}', '--accent:' + acc, s, 1)
    return s.replace('<svg ', f'<svg class="il" style="left:{x}px;top:{y}px;width:{w}px;height:{w}px;' , 1).replace('style="left', 'style="left', 1).replace(';" style="', ';', 1) if False else s.replace('<svg ', f'<svg class="il" data-pos="1" ', 1).replace('style="', f'style="left:{x}px;top:{y}px;width:{w}px;height:{w}px;', 1)
p2 = [
 f'<div class="p v2" style="background:{MI};color:{IN}"><div class="tag">ԱՌԱՔՈՒՄ</div>{a("delivery",230,120,640,acc=CO)}<h1 style="left:72px;bottom:150px;font-size:190px">Առաքում<br>նույն օրը</h1><div class="b" style="left:72px;bottom:72px">Երևանում՝ ամեն օր</div></div>',
 f'<div class="p v2" style="background:{C2};color:{IN}"><h1 style="left:72px;top:250px;font-size:205px">Պատվիրիր<br>մինչև 14:00,<br><span style="color:{CO}">ստացիր<br>այսօր</span></h1>{a("clock",640,900,380,acc=SU)}</div>',
 f'<div class="p v2" style="background:{CO};color:{C2}"><div class="tag">ԿԱՐՈՒՍԵԼ · 1 / 4</div><h1 style="left:72px;top:170px;font-size:205px">Ինչպես<br>պատվիրել<br>3 քայլով</h1>{a("phone-chat",580,870,450,ink="#F8F0E8",acc=IN)}<div class="sw" style="right:auto;left:72px">Թերթիր →</div></div>',
 f'<div class="p v2" style="background:{C2};color:{IN}"><div class="tag">ԿԱՐՈՒՍԵԼ · 2 / 4</div><div class="num" style="left:60px;top:190px;font-size:420px;color:{CO}">1</div><h1 style="left:72px;top:570px;font-size:190px">Գրիր մեզ</h1><div class="b" style="left:72px;top:770px;width:760px">Instagram-ով կամ Telegram-ով։<br>Պատասխանում ենք արագ։</div>{a("hello",600,880,430,acc=MI)}</div>',
 f'<div class="p v2" style="background:{IN};color:{C2}"><div class="tag">ԱՌԱՋԱՐԿ</div><div class="num" style="left:60px;top:210px;font-size:500px;color:{SU}">−15%</div><h1 style="left:72px;top:660px;font-size:150px">առաջին<br>պատվերին</h1>{a("discount",620,860,420,ink="#F8F0E8",acc=CO)}<div class="cta" style="left:72px;bottom:72px;background:{SU};color:{IN}">Պատվիրել</div></div>',
 f'<div class="p v2" style="background:{SU};color:{IN}">{a("thumbs-up",250,90,580,acc=C2)}<h1 style="left:72px;bottom:190px;font-size:150px">Շնորհակալ ենք<br>վստահության<br>համար</h1><div class="b" style="left:72px;bottom:72px">Օրինակ խանութ · առցանց</div></div>']
page('v2-clean-line', ['bebas'], c2, p2, dict(name='Մաքուր գծային', pack='Ա', fonts='Bebas Neue', colours=[MI, CO, IN, C2, SU]))

# ---------- 3. Earthy: Pack C people + Armenian Olive ----------
CRM, SG, SA, TE, BR, W = '#F6E9D8', '#9CAA80', '#F8897A', '#C54F3C', '#6B4423', '#FFFDF8'
c3 = f'''.v3 h1{{font-family:'olive','Train One';text-transform:uppercase;font-weight:400;line-height:1.16;position:absolute;letter-spacing:.02em}} .v3 .b{{position:absolute;font-size:38px;font-weight:600;line-height:1.4}}
.v3 .num{{font-family:'olive','Train One';position:absolute;line-height:.9}} .v3 .fr{{position:absolute;border:3px solid {BR};border-radius:28px}}'''
c = lambda n, x, y, w: svg('hf-c', n, extra=f'style="left:{x}px;top:{y}px;width:{w}px;height:{w}px"')
p3 = [
 f'<div class="p v3" style="background:{CRM};color:{BR}"><div class="tag">ՆՈՐ ՍԵԶՈՆ</div>{c("hairdresser",120,130,840)}<h1 style="left:72px;bottom:140px;font-size:96px">Նոր սեզոն,<br>նոր կերպար</h1><div class="b" style="left:72px;bottom:68px">Գրանցումը բաց է</div></div>',
 f'<div class="p v3" style="background:{SG};color:{W}"><div class="fr" style="inset:48px;border-color:{W}"></div><h1 data-r="970" style="left:110px;top:430px;font-size:86px">Գեղեցկությունը<br>սկսվում է<br>խնամքից</h1><div class="b" style="left:110px;bottom:120px">Օրինակ սրահ</div></div>',
 f'<div class="p v3" style="background:{W};color:{BR}"><div class="tag">ԿԱՐՈՒՍԵԼ · 1 / 5</div><h1 style="left:72px;top:190px;font-size:98px">Մազերի<br>խնամքը<br>ձմռանը</h1><div class="b" style="left:72px;top:590px;color:{TE}">4 պարզ խորհուրդ</div>{c("makeup",430,640,640)}<div class="sw" style="right:auto;left:72px">Թերթիր →</div></div>',
 f'<div class="p v3" style="background:{CRM};color:{BR}"><div class="tag">ԿԱՐՈՒՍԵԼ · 3 / 5</div><div class="num" style="left:72px;top:190px;font-size:230px;color:{TE}">02</div><h1 style="left:72px;top:470px;font-size:92px">Խոնավացրու</h1><div class="b" style="left:72px;top:620px;width:620px">Շաբաթը մեկ անգամ դիմակ՝ ծայրերից մինչև մեջտեղը։</div>{c("plant",500,760,560)}</div>',
 f'<div class="p v3" style="background:{TE};color:{W}"><div class="tag">ՆՎԵՐ</div>{c("gift",170,120,740)}<h1 style="left:72px;bottom:250px;font-size:104px">Նվեր քարտ</h1><div class="b" style="left:72px;bottom:176px">Նվեր, որ միշտ սազում է</div><div class="cta" style="left:72px;bottom:64px;background:{W};color:{TE}">Պատվիրել</div></div>',
 f'<div class="p v3" style="background:{W};color:{BR}"><div class="tag">ԱԶԱՏ ԺԱՄԵՐ</div><h1 style="left:72px;top:200px;font-size:92px">Այս շաբաթ</h1><div class="b" style="left:72px;top:350px;font-size:46px;line-height:1.7">Ուրբաթ · 15:00<br>Շաբաթ · 11:00<br>Կիրակի · 13:30</div>{c("calendar",430,650,620)}<div class="b" style="left:72px;bottom:68px;color:{TE}">Գրեք մեզ՝ կպահենք ձեր ժամը</div></div>']
page('v3-earthy', ['olive'], c3, p3, dict(name='Հողագույն', pack='Գ', fonts='Armenian Olive', colours=[CRM, SG, SA, TE, BR, W]))

# ---------- 5. Profession characters: Pack D + Artsakh ----------
d5 = V + 'v5-characters'; os.makedirs(d5, exist_ok=True)
for n in ['barista', 'florist', 'gardener', 'gift', 'waiter', 'hairdresser', 'courier', 'reception']:
    Image.open(f'{L}illustrations/hf-d/png/{n}.png').resize((900, 900), Image.LANCZOS).save(f'{d5}/{n}.png')
CO5, MU, DE, TL, CR5 = '#F08A6B', '#E9B03A', '#3F6FA8', '#21343A', '#F6EEE0'
c5 = f'''.v5 h1{{font-family:'artsakh','artsakh-en','Noto Sans Armenian';text-transform:uppercase;font-weight:400;line-height:1.05;position:absolute;letter-spacing:.01em}} .v5 .b{{position:absolute;font-size:40px;font-weight:600;line-height:1.35}}
.v5 .num{{font-family:'artsakh','artsakh-en','Noto Sans Armenian';position:absolute;line-height:.85}} .v5 img{{position:absolute;display:block}} .v5 .o{{position:absolute;border-radius:50%}}'''
ch = lambda n, x, y, w: f'<img src="{n}.png" style="left:{x}px;top:{y}px;width:{w}px;height:{w}px">'
p5 = [
 f'<div class="p v5" style="background:{MU};color:{TL}"><div class="tag">ՄԵՐ ԹԻՄԸ</div><div class="o" style="left:210px;top:120px;width:660px;height:660px;background:{CR5}"></div>{ch("barista",190,110,700)}<h1 style="left:72px;bottom:150px;font-size:150px">Նա գիտի ձեր<br>սիրած սուրճը</h1><div class="b" style="left:72px;bottom:72px">Ծանոթացեք մեր բարիստայի հետ</div></div>',
 f'<div class="p v5" style="background:{TL};color:{CR5}"><h1 style="left:72px;top:260px;font-size:250px">Բաց ենք<br><span style="color:{MU}">ամեն օր</span></h1><div class="b" style="left:72px;top:800px;font-size:64px;font-weight:800">9:00 – 21:00</div>{ch("reception",520,800,560)}<div class="b" style="left:72px;bottom:72px">Օրինակ բրենդ</div></div>',
 f'<div class="p v5" style="background:{CO5};color:{TL}"><div class="tag">ԿԱՐՈՒՍԵԼ · 1 / 5</div><h1 style="left:72px;top:190px;font-size:170px">Ինչպես ընտրել<br>ծաղկեփունջ</h1><div class="b" style="left:72px;top:560px">3 պարզ խորհուրդ</div><div class="o" style="left:330px;top:640px;width:700px;height:700px;background:{CR5}"></div>{ch("florist",320,620,720)}<div class="sw" style="right:auto;left:72px">Թերթիր →</div></div>',
 f'<div class="p v5" style="background:{CR5};color:{TL}"><div class="tag">ԿԱՐՈՒՍԵԼ · 2 / 5</div><div class="num" style="left:66px;top:180px;font-size:330px;color:{CO5}">01</div><h1 style="left:72px;top:510px;font-size:150px">Սկսիր գույնից</h1><div class="b" style="left:72px;top:690px;width:620px">Ընտրիր մեկ գլխավոր գույն և երկու հանգիստ երանգ։</div><div class="o" style="left:520px;top:800px;width:500px;height:500px;background:{MU}"></div>{ch("gardener",490,770,560)}</div>',
 f'<div class="p v5" style="background:{DE};color:{CR5}"><div class="tag">ԱՌԱՋԱՐԿ</div><div class="num" style="left:60px;top:250px;font-size:330px;color:{MU};font-family:Noto Sans Armenian,sans-serif;font-weight:800;letter-spacing:-.03em">−10%</div><h1 style="left:72px;top:640px;font-size:150px">առաջին այցին</h1>{ch("gift",520,760,560)}<div class="cta" style="left:72px;bottom:72px;background:{CR5};color:{TL}">Գրանցվել</div></div>',
 f'<div class="p v5" style="background:{CR5};color:{TL}"><div class="o" style="left:40px;top:250px;width:330px;height:330px;background:{CO5}"></div><div class="o" style="left:375px;top:250px;width:330px;height:330px;background:{MU}"></div><div class="o" style="left:710px;top:250px;width:330px;height:330px;background:{DE}"></div>{ch("waiter",20,210,370)}{ch("hairdresser",355,210,370)}{ch("courier",690,210,370)}<h1 style="left:72px;top:700px;font-size:170px">Մենք այստեղ<br>ենք ձեզ համար</h1><div class="b" style="left:72px;bottom:72px">Գրեք մեզ ցանկացած ժամի</div></div>']
page('v5-characters', ['artsakh'], c5, p5, dict(name='Կերպարներով', pack='Դ', fonts='Artsakh', colours=[CO5, MU, DE, TL, CR5]))

# ---------- 6. Premium frames: the owner's real photos, layouts after her references ----------
d6 = V + 'v6-premium-frames'; os.makedirs(d6, exist_ok=True)
for n in ['p02', 'p03', 'p07', 'p09', 'p14', 'p15']:
    im = Image.open(f'{L}photos/jpg/{n}.jpg').convert('RGB'); r = 1400 / max(im.size); im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS).save(f'{d6}/{n}.jpg', quality=90)
DG, LI, SGE, CR6 = '#0F2E2A', '#B8F070', '#A9C7A0', '#F3EBDD'
c6 = f'''.v6{{font-family:'Noto Sans Armenian',system-ui,sans-serif}} .v6 img{{position:absolute;object-fit:cover;display:block}} .v6 h1{{position:absolute;font-weight:800;line-height:1.08;letter-spacing:-.01em}}
.v6 .b{{position:absolute;font-size:36px;font-weight:600;line-height:1.4}} .v6 .mono{{position:absolute;font-size:27px;font-weight:700;letter-spacing:.16em;line-height:1.25;text-transform:uppercase}}
.v6 .tab{{position:absolute;background:{LI};color:{DG};padding:14px 22px 16px;font-size:27px;font-weight:700;letter-spacing:.14em;line-height:1.2;text-transform:uppercase}}
.v6 .chip{{position:absolute;display:inline-flex;align-items:center;gap:12px;padding:12px 26px 14px;border-radius:999px;font-size:32px;font-weight:700}}'''
im6 = lambda n, st: f'<img src="{n}.jpg" style="{st}">'
p6 = [
 # 1. photo with outline frame, side panels and a dark card
 f'<div class="p v6" style="color:{CR6}">{im6("p09","inset:0;width:100%;height:100%;object-position:50% 40%")}<div class="a" style="left:0;top:170px;width:150px;height:560px;background:{SGE};opacity:.9;clip-path:polygon(0 0,100% 14%,100% 100%,0 86%)"></div><div class="a" style="right:0;top:420px;width:96px;height:760px;background:rgba(255,255,255,.22);clip-path:polygon(0 8%,100% 0,100% 100%,0 100%)"></div><div class="a" style="left:150px;top:104px;width:780px;height:1140px;border:3px solid #fff;border-radius:30px"></div>'
 f'<div class="a" style="left:738px;top:104px;width:112px;height:236px;background:{SGE};clip-path:polygon(0 0,100% 0,100% 100%,50% 84%,0 100%)"></div><div class="a" style="left:768px;top:176px;width:52px;height:52px;background:{DG};clip-path:polygon(0 40%,34% 40%,34% 0,66% 0,66% 40%,100% 40%,100% 100%,0 100%)"></div>'
 f'<div class="a" style="left:150px;top:790px;width:340px;height:80px;background:{DG};border-radius:30px 30px 0 0"></div><div class="a" style="left:150px;top:850px;width:780px;height:394px;background:{DG};border-radius:0 30px 30px 30px"></div><div class="chip" style="left:228px;top:900px;border:2px solid {CR6}">⌂ Նոր սեզոն</div><h1 data-r="880" style="left:228px;top:990px;font-size:78px">Քո ճանապարհը<br>սկսվում է այստեղ</h1></div>',
 # 2. lime outline frame with label tabs
 f'<div class="p v6" style="color:#fff">{im6("p02","inset:0;width:100%;height:100%;object-position:40% 20%")}<div class="a" style="inset:0;background:linear-gradient(180deg,rgba(15,46,42,.45),rgba(15,46,42,0) 30%)"></div><h1 style="left:132px;top:56px;font-size:62px;letter-spacing:.14em">ՕՐԻՆԱԿ\\\\</h1><div class="mono" style="left:132px;top:138px">Ն &nbsp; <span style="background:{LI};color:{DG};padding:2px 12px">Մ</span> &nbsp; Կ</div>'
 f'<div class="a" style="left:132px;top:210px;width:816px;height:950px;border:6px solid {LI}"></div><div class="tab" style="left:132px;top:210px">Ժամանակակից և հանգիստ,<br>ոճային ու պարզ</div><div class="tab" style="left:872px;top:210px;width:76px;height:330px;padding:16px 0;writing-mode:vertical-rl;text-align:left;line-height:1.3">Մոդել / Ա-15417</div><div class="tab" style="left:132px;top:1084px">Աշուն · նոր հավաքածու</div></div>',
 # 3. giant number behind the subject (studio photo blended into the colour)
 f'<div class="p v6" style="background:{CR6};color:{DG}"><div class="a" style="left:0;top:0;width:1080px;height:820px;background:{SGE}"></div><h1 data-bleed style="left:250px;top:330px;font-size:900px;line-height:.8;color:{CR6};letter-spacing:-.04em;white-space:nowrap">07</h1>{im6("p03","left:150px;top:330px;width:780px;height:975px;mix-blend-mode:multiply;filter:brightness(1.16) contrast(1.08);-webkit-mask-image:radial-gradient(ellipse 60% 56% at 52% 52%,#000 58%,transparent 96%);mask-image:radial-gradient(ellipse 60% 56% at 52% 52%,#000 58%,transparent 96%)")}<div class="mono" style="left:110px;top:500px;font-size:24px">Մարզիկ //<br>շարք</div><div class="mono" style="right:60px;top:500px;font-size:24px">2026 // սեզոն 07</div><h1 style="left:110px;top:610px;font-size:92px;line-height:.95">ՄՐՑՄԱՆ<br>ՕՐ</h1><div class="mono" style="right:72px;top:64px;font-size:30px">⚡ Օրինակ բրենդ</div></div>',
 # 4. dark field, inset photo, huge lime headline over it
 f'<div class="p v6" style="background:{DG};color:{LI}"><h1 style="left:72px;top:64px;font-size:84px;font-weight:600">Մեր արժեքները</h1><div class="mono" style="right:72px;top:86px;color:{DG};background:{CR6};padding:8px 16px">Օրինակ</div>{im6("p15","left:165px;top:220px;width:750px;height:820px;object-position:50% 20%")}<h1 style="left:72px;top:640px;font-size:150px;line-height:.95;font-weight:600">Ինչն է<br>մեզ համար<br>կարևոր</h1><div class="b" style="left:72px;bottom:56px;font-size:42px">Մեր արժեքներն ու տեսլականը։</div></div>',
 # 5. flat lime, heavy number biting into a rounded photo
 f'<div class="p v6" style="background:{LI};color:{DG}"><h1 style="left:0;width:1080px;text-align:center;top:60px;font-size:60px;letter-spacing:.06em">ՕՐԻՆԱԿ</h1><div class="b" style="left:0;width:1080px;text-align:center;top:170px;font-size:52px;font-weight:700;line-height:1.2">Միայն այս շաբաթ՝<br>բոլոր հեծանիվները</div>{im6("p14","left:54px;top:590px;width:972px;height:500px;border-radius:30px;object-position:50% 62%")}<h1 data-deco style="left:0;width:1080px;text-align:center;top:300px;font-size:370px;line-height:1;font-weight:800;letter-spacing:-.03em">−40%</h1><div class="b" style="left:0;width:1080px;text-align:center;top:1130px;font-size:60px;font-weight:800">Կհասցնե՞ս</div><div class="b" style="left:0;width:1080px;text-align:center;top:1240px;font-size:26px;font-weight:500">Օրինակ առաջարկ։ Թվերը հորինված են ցուցադրության համար։</div></div>',
 # 6. card on dark with a photo column and floating interface chips
 f'<div class="p v6" style="background:{DG};color:{DG}"><div class="a" style="left:90px;top:270px;width:900px;height:810px;background:{CR6};border-radius:38px"></div><h1 data-r="530" style="left:138px;top:330px;font-size:80px;color:#E4572E">Նոր ձև՝<br>ճամփոր-<br>դելու</h1>{im6("p07","left:550px;top:320px;width:392px;height:680px;border-radius:16px;object-position:50% 60%")}<div class="a" style="left:670px;top:270px;width:100px;height:100px;border-radius:50%;background:#1F7A78;color:{CR6};display:grid;place-items:center;font-size:44px;font-weight:800">օր</div>'
 f'<div class="chip" style="left:420px;top:810px;background:{LI};color:{DG};border:5px solid {CR6}">Ամրագրված է ✓</div><div class="a" style="left:726px;top:850px;width:196px;padding:18px 10px 14px;background:#6FA8DC;border-radius:12px;color:#fff;text-align:center;font-size:25px;font-weight:800;line-height:1.2">3 օր<br>Դիլիջանում<div style="margin-top:14px;background:#fff;color:{DG};border-radius:999px;font-size:20px;padding:6px 0">Փոխել</div></div><h1 style="left:138px;top:960px;font-size:64px;color:#E4572E">օրինակ</h1></div>']
page('v6-premium-frames', [], c6, p6, dict(name='Պրեմիում շրջանակներ', pack='լուսանկարներ', fonts='Noto Sans Armenian', colours=[DG, LI, SGE, CR6]))
print('built 6')


# ---------- Package "Premium frames": 9-post grid + 5-slide carousel, one sample brand (a city store) ----------
def photos(folder, names):
    os.makedirs(folder, exist_ok=True)
    for n in names:
        im = Image.open(f'{L}photos/jpg/{n}.jpg').convert('RGB'); r = 1500 / max(im.size); im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS).save(f'{folder}/{n}.jpg', quality=90)
BM = lambda col, mark, x=838: f'<div class="a" style="left:{x}px;top:60px;width:112px;height:226px;background:{col};clip-path:polygon(0 0,100% 0,100% 100%,50% 84%,0 100%)"></div><div class="a" style="left:{x+30}px;top:128px;width:52px;height:52px;background:{mark};clip-path:polygon(0 40%,34% 40%,34% 0,66% 0,66% 40%,100% 40%,100% 100%,0 100%)"></div>'
s2 = f'<div class="p v6" style="background:{LI};color:{DG}"><div class="a" style="inset:60px;border:3px solid {DG};border-radius:30px"></div>{BM(DG, LI)}<div class="mono" style="left:120px;top:128px">Օրինակ · քաղաքային խանութ</div><h1 data-r="960" style="left:120px;top:420px;font-size:138px;line-height:.98">Քիչ իրեր,<br>շատ<br>ճանապարհ</h1><div class="chip" style="left:120px;bottom:128px;background:{DG};color:{LI}">⌂ Մեր մոտեցումը</div></div>'
s4 = f'<div class="p v6" style="background:{DG};color:{LI}"><div class="a" style="right:0;top:150px;width:170px;height:620px;background:{SGE};opacity:.9;clip-path:polygon(0 14%,100% 0,100% 86%,0 100%)"></div><div class="mono" style="left:72px;top:80px;color:{CR6}">Օրինակ · աշխատանքային ժամեր</div><h1 style="left:72px;top:330px;font-size:170px;line-height:.95;font-weight:700">Բաց ենք<br>ամեն օր</h1><div class="tab" style="left:72px;top:730px;font-size:70px;letter-spacing:.02em;padding:18px 34px 22px">10:00 – 20:00</div><div class="b" style="left:72px;bottom:72px;color:{CR6}">Երևան · օրինակ հասցե 12</div></div>'
s8 = f'<div class="p v6" style="background:{CR6};color:{DG}"><div class="a" style="left:60px;top:60px;width:960px;height:1230px;border:3px solid {DG};border-radius:30px"></div><div class="tab" style="left:60px;top:60px;border-radius:30px 0 0 0;background:{DG};color:{LI}">Մեր արժեքները</div><h1 data-deco style="left:120px;top:250px;font-size:240px;line-height:.6;color:{SGE}">«</h1><h1 style="left:120px;top:400px;font-size:86px;line-height:1.12;font-weight:700;width:840px">Հավատում ենք լավ պատրաստված իրերին, որոնք երկար են ծառայում։</h1><div class="b" style="left:120px;bottom:128px">Օրինակ բրենդ</div></div>'
cov = (f'<div class="p v6" style="color:#fff">{im6("p10","inset:0;width:100%;height:100%;object-position:50% 50%")}<div class="a" style="inset:0;background:linear-gradient(180deg,rgba(15,46,42,.35),rgba(15,46,42,0) 30%,rgba(15,46,42,0) 45%,rgba(15,46,42,.82) 100%)"></div>'
       f'<div class="a" style="left:72px;top:72px;width:936px;height:1206px;border:6px solid {LI}"></div><div class="tab" style="left:72px;top:72px">Կարուսել · 1 / 5</div><h1 data-r="950" style="left:130px;bottom:240px;font-size:112px;line-height:1;white-space:nowrap">3 իր, որ պետք<br>են աշնանը</h1><div class="tab" style="right:72px;bottom:72px">Թերթիր →</div></div>')
def step(bg, fg, acc, num, title, body, img, pos, k):
    return (f'<div class="p v6" style="background:{bg};color:{fg}"><div class="mono" style="left:72px;top:80px">Կարուսել · {k} / 5</div><h1 data-deco data-r="500" style="left:60px;top:150px;font-size:400px;line-height:.9;color:{acc};letter-spacing:-.03em">{num}</h1>'
            f'{im6(img, "left:500px;top:150px;width:508px;height:760px;border-radius:30px;object-position:" + pos)}<div class="a" style="left:500px;top:150px;width:508px;height:760px;border:3px solid {fg};border-radius:30px;transform:translate(-22px,22px)"></div>'
            f'<h1 style="left:72px;top:960px;font-size:104px">{title}</h1><div class="b" style="left:72px;top:1110px;width:900px;font-size:40px">{body}</div></div>')
fr_c2 = step(DG, CR6, LI, '01', 'Տաք վերարկու', 'Մուգ գույնը սազում է ամեն ինչի հետ և չի հոգնեցնում։', 'p15', '50% 22%', 2)
fr_c3 = step(CR6, DG, SGE, '02', 'Հարմար կոշիկ', 'Որ երկար քայլելուց հետո էլ ոտքը չհոգնի։', 'p09', '50% 62%', 3)
fr_c4 = step(LI, DG, DG, '03', 'Շարֆ և ակնոց', 'Երկու մանրուք, որ ամբողջ տեսքը հավաքում են։', 'p02', '40% 22%', 4)
fr_c5 = (f'<div class="p v6" style="background:{DG};color:{CR6}"><div class="mono" style="left:72px;top:80px">Կարուսել · 5 / 5</div>{im6("p13","left:150px;top:190px;width:780px;height:520px;border-radius:30px;object-position:50% 50%")}<div class="a" style="left:150px;top:190px;width:780px;height:520px;border:3px solid {LI};border-radius:30px;transform:translate(22px,22px)"></div>'
      f'<h1 style="left:72px;top:780px;font-size:116px;color:{LI};line-height:.98">Պահիր այս<br>փոստը</h1><div class="b" style="left:72px;top:1090px;font-size:42px">Եվ գրիր մեզ՝ կօգնենք ընտրել չափսը։</div><div class="chip" style="left:72px;bottom:72px;background:{LI};color:{DG}">Գրել մեզ →</div></div>')
PK = V + 'pk-premium-frames/'
photos(PK + 'grid', ['p02', 'p03', 'p07', 'p09', 'p10', 'p14', 'p15']); photos(PK + 'carousel', ['p02', 'p09', 'p10', 'p13', 'p15'])
grid = [p6[0], s2, p6[1], s4, p6[2], p6[4], p6[3], s8, cov]
page('pk-premium-frames/grid', [], c6, grid, dict(name='Պրեմիում շրջանակներ · ցանց'), cols=3, zoom=1, pat=("'Noto Sans Armenian',sans-serif", [3, 7]))
page('pk-premium-frames/carousel', [], c6, [cov, fr_c2, fr_c3, fr_c4, fr_c5], dict(name='Պրեմիում շրջանակներ · կարուսել'), cols=5, zoom=1)
print('package built')


# ---------- Package 1 as a full set: 20 templates in ONE style = 7 with a photo + 6 with an illustration + 7 simple (owner, 2026-11-28) ----------
# Everything already built is kept; the new ones reuse the same parts (30px frames, bookmark ribbon, tabs, chips, giant numbers) so the three kinds sit together.
# Illustrations = pack B, recoloured into the package palette and always placed on a cream card or circle (their ink is dark).
sys.path.insert(0, L + 'guide'); import recolour as _rc
R6 = dict(dark=DG, light=CR6, soft=SGE, strong='#1F7A78', bright=LI, pop='#E4572E')
def b6(name, x, y, w):
    raw = open(f'{L}illustrations/hf-b/svg/{name}.svg').read(); orig = re.search(r'style="([^"]*)"', raw).group(1)
    t = _rc.svg(raw, 'hf-b', R6); st = re.search(r'style="([^"]*)"', t).group(1)
    return t.replace('<svg ', f'<svg class="il" data-o="{orig}" ', 1).replace(f'style="{st}"', f'style="left:{x}px;top:{y}px;width:{w}px;height:{w}px;{st}"', 1)
V6 = lambda bg, fg, inner: f'<div class="p v6" style="background:{bg};color:{fg}">{inner}</div>'
FR = f'<div class="a" style="inset:60px;border:3px solid {DG};border-radius:30px"></div>'
# -- photo 7: thick frame with a label block grown out of its corner
n1 = (f'<div class="p v6" style="color:{DG}">{im6("p01","inset:0;width:100%;height:100%;object-position:50% 30%")}<div class="a" style="inset:54px;border:26px solid {LI};border-radius:70px"></div>'
      f'<div class="a" style="right:54px;top:54px;width:610px;height:300px;background:{LI};border-radius:0 70px 0 60px"></div><div class="mono" style="left:486px;top:104px">Օրինակ · աշուն</div><h1 data-r="990" style="left:486px;top:150px;font-size:76px;line-height:1">Նոր<br>հավաքածու</h1>'
      f'<div class="tab" style="left:290px;bottom:54px;width:500px;text-align:center;border-radius:24px 24px 0 0">Արդեն խանութում</div></div>')
# -- illustration 1-6
i1 = V6(SGE, DG, f'<div class="a" style="left:110px;top:120px;width:860px;height:1030px;background:{CR6};border-radius:38px"></div>{BM(DG, LI, 800)}<h1 style="left:170px;top:220px;font-size:100px;line-height:1">Միացիր<br><span style="color:#1F7A78">մեր էջին</span></h1><div class="b" style="left:170px;top:480px;width:640px">Նորություններ և առաջարկներ՝ ամեն շաբաթ։</div>{b6("hello", 270, 560, 620)}<div class="mono" style="left:0;width:1080px;text-align:center;bottom:84px">Օրինակ բրենդ</div>')
i2 = V6(DG, CR6, f'<div class="mono" style="left:72px;top:80px">Օրինակ · նորություն</div><h1 style="left:72px;top:170px;font-size:112px;line-height:1;color:{LI}">Նոր ժամեր,<br>նույն մենք</h1><div class="a" style="left:250px;top:470px;width:580px;height:580px;border-radius:50%;background:{CR6}"></div>{b6("clock", 255, 475, 570)}<div class="tab" style="left:170px;top:1010px;width:740px;text-align:center;border-radius:20px;font-size:38px;letter-spacing:.02em;text-transform:none">Բաց ենք ամեն օր՝ 10:00–20:00</div><div class="chip" style="left:72px;bottom:72px;border:2px solid {CR6}">Գրել մեզ →</div>')
i3 = V6(LI, DG, f'<div class="a" style="left:150px;top:120px;width:780px;height:640px;border:3px solid {DG};border-radius:30px;transform:translate(22px,22px)"></div><div class="a" style="left:150px;top:120px;width:780px;height:640px;background:{CR6};border-radius:30px"></div>{b6("gift", 220, 110, 640)}<h1 style="left:72px;top:850px;font-size:116px;line-height:1">Նվեր՝<br>ամեն գնումից</h1><div class="chip" style="left:72px;bottom:72px;background:{DG};color:{LI}">Իմանալ ավելին →</div>')
i4 = V6(DG, CR6, f'<div class="mono" style="left:72px;top:80px">Օրինակ · առաջարկ</div><h1 data-deco style="left:60px;top:150px;font-size:330px;line-height:1;color:{LI};letter-spacing:-.03em">−15%</h1><h1 style="left:72px;top:570px;font-size:92px;line-height:1.05">առաջին<br>պատվերին</h1><div class="a" style="left:560px;top:770px;width:470px;height:470px;border-radius:50%;background:{CR6}"></div>{b6("discount", 550, 760, 490)}<div class="chip" style="left:72px;bottom:72px;background:{LI};color:{DG}">Պատվիրել</div>')
i5 = V6(CR6, DG, FR + f'<div class="tab" style="left:60px;top:60px;border-radius:30px 0 0 0;background:{DG};color:{LI}">Խորհուրդ</div><h1 data-deco style="left:120px;top:250px;font-size:240px;line-height:.6;color:{SGE}">«</h1><h1 style="left:120px;top:400px;font-size:78px;line-height:1.14;font-weight:700;width:840px">Լավ իրը երկար է ծառայում, եթե ճիշտ ես խնամում։</h1>{b6("idea", 540, 740, 500)}<div class="b" style="left:120px;bottom:128px">Օրինակ բրենդ</div>')
i6 = V6(SGE, DG, ''.join(f'<div class="a" style="left:{90 + 310 * k}px;top:170px;width:280px;height:280px;border-radius:50%;background:{CR6}"></div>' + b6(n, 80 + 310 * k, 160, 300) for k, n in enumerate(['support', 'shopping', 'delivery']))
        + f'<h1 style="left:72px;top:570px;font-size:118px;line-height:1">Մենք այստեղ<br>ենք ձեզ համար</h1><div class="b" style="left:72px;top:880px;width:820px;font-size:40px">Խորհուրդ, պատվեր, առաքում՝ մեկ տեղում։</div><div class="tab" style="left:72px;bottom:72px;background:{DG};color:{LI}">Գրիր մեզ →</div>')
# -- simple 4-7
row = lambda k, lab, val: (f'<div class="a" style="left:200px;top:{650 + 150 * k}px;width:680px;height:116px;border:3px solid {LI};border-radius:999px"></div><div class="b" style="left:250px;top:{683 + 150 * k}px;font-size:34px;color:{CR6}">{lab}</div>'
                           f'<h1 style="left:560px;width:270px;text-align:right;top:{666 + 150 * k}px;font-size:62px;line-height:1.2;color:{LI}">{val}</h1>')
s5 = V6(CR6, DG, f'<div class="a" style="left:140px;top:140px;width:800px;height:1010px;background:{DG};border-radius:60px"></div><h1 style="left:140px;width:800px;text-align:center;top:210px;font-size:96px;line-height:1.05;color:{LI}">Ամեն ինչ<br>մեկ տեղում</h1><div class="b" style="left:230px;width:620px;text-align:center;top:470px;font-size:34px;color:{SGE}">Մեր շաբաթը՝ երեք թվով</div>'
        + row(0, 'Նոր ապրանք', '24') + row(1, 'Նոր գույն', '+3') + row(2, 'Առաքում', '2 օր') + f'<div class="mono" style="left:0;width:1080px;text-align:center;bottom:84px">Օրինակ թվեր</div>')
s6 = V6(DG, CR6, f'<h1 data-deco style="left:72px;top:64px;font-size:96px;line-height:1;color:{LI}">→</h1><h1 data-deco style="right:72px;top:62px;font-size:70px;color:{LI}">04</h1><h1 style="left:72px;width:936px;text-align:right;top:600px;font-size:140px;line-height:1.02">այս ամիսը<br><span style="color:{LI}">*</span> քոնն է</h1><div class="b" style="left:292px;width:716px;text-align:right;top:940px;font-size:38px">Պետք չէ կատարյալ լինել, բավական է մեկ փոքր քայլ ամեն օր։</div><div class="mono" style="left:72px;bottom:130px">Օրինակ բրենդ</div><div class="a" style="left:72px;bottom:96px;width:936px;height:4px;background:{LI}"></div>')
s7 = V6(DG, CR6, f'<div class="mono" style="left:72px;top:80px">Օրինակ ստուդիա</div><h1 data-deco style="right:72px;top:62px;font-size:96px;line-height:1;color:{LI}">↗</h1><div class="a" style="left:72px;top:190px;width:936px;height:3px;background:{SGE}"></div>'
        f'<h1 style="left:72px;top:250px;font-size:92px;line-height:1.1">հավաքածու,<br>որին սպասում էիր</h1><div class="chip" style="left:72px;top:500px;background:{LI};color:{DG}">Արդեն խանութում →</div>'
        f'<h1 data-bleed style="left:-40px;bottom:-40px;font-size:690px;line-height:1;color:{LI};letter-spacing:-.06em;white-space:nowrap">նոր</h1>')
st8 = lambda k, t, b_: (f'<div class="a" style="left:120px;top:{570 + 200 * k}px;width:116px;height:116px;border-radius:50%;background:{DG};color:{LI};display:grid;place-items:center;font-size:56px;font-weight:800">{k + 1}</div>'
                        f'<h1 style="left:280px;top:{566 + 200 * k}px;font-size:60px;line-height:1.14">{t}</h1><div class="b" style="left:280px;top:{640 + 200 * k}px;font-size:32px">{b_}</div>')
s9 = V6(CR6, DG, FR + BM(DG, LI) + f'<div class="tab" style="left:60px;top:60px;border-radius:30px 0 0 0;background:{DG};color:{LI}">Ինչպես պատվիրել</div><h1 style="left:120px;top:230px;font-size:120px;line-height:1">3 պարզ<br>քայլ</h1>'
        + st8(0, 'Գրիր մեզ', 'Instagram-ով կամ Telegram-ով') + st8(1, 'Ընտրիր օրը', 'Կհարմարվենք քեզ') + st8(2, 'Ստացիր', 'Վճարիր տեղում') + f'<div class="chip" style="left:120px;bottom:118px;background:{DG};color:{LI}">Գրել մեզ →</div>')
SET = [p6[0], p6[1], p6[2], p6[4], p6[3],   cov, n1, i1, i2, i3,   i4, i5, i6, s2, s4,   s8, s5, s6, s7, s9]
KIND = ['photo'] * 7 + ['illustration'] * 6 + ['simple'] * 7
photos(PK + 'set', ['p01', 'p02', 'p03', 'p09', 'p10', 'p14', 'p15']); photos(PK + 'mix', ['p01', 'p02', 'p09'])
page('pk-premium-frames/set', [], c6, SET, dict(name='Պրեմիում շրջանակներ · 20 կաղապար', kinds=KIND), cols=5, zoom=1, pat=("'Noto Sans Armenian',sans-serif", [14]))
page('pk-premium-frames/mix', [], c6, [p6[0], i1, s2, s6, n1, i3, i4, s5, p6[1]], dict(name='Պրեմիում շրջանակներ · խառը ցանց'), cols=3, zoom=1)
print('set of 20 built')

# ---------- Package "Playful": 9-post grid + 5-slide carousel, sample brand: a cafe. ArmBahamas headlines avoid the letter ք. ----------
def v1p(bg, fg, inner): return f'<div class="p v1" style="background:{bg};color:{fg}">{inner}</div>'
pl_cover = v1p(PE, K, f'<div class="tag">ԿԱՐՈՒՍԵԼ · 1 / 5</div><div class="num" style="left:66px;top:170px;font-size:420px;color:{CR}">3</div><h1 style="left:72px;top:540px;font-size:100px">բան, որ<br>չգիտեիր<br>սուրճի մասին</h1>{e("cup-read",x=640,y=900,w=400)}<div class="sw" style="right:auto;left:72px">Թերթիր →</div>')
def pl_step(bg, fg, acc, num, title, body, illo, k):
    return v1p(bg, fg, f'<div class="tag">ԿԱՐՈՒՍԵԼ · {k} / 5</div><div class="num" style="left:66px;top:190px;font-size:300px;color:{acc}">{num}</div><h1 style="left:72px;top:500px;font-size:100px">{title}</h1><div class="b" style="left:72px;top:760px;width:540px">{body}</div>{e(illo,x=560,y=850,w=470)}')
pl_c2 = pl_step(CR, K, O, '01', 'Սուրճի հատիկը<br>պտղի կորիզ է', 'Սուրճի ծառը տալիս է կարմիր պտուղ, իսկ հատիկը դրա կորիզն է։', 'croissant', 2)
pl_c3 = pl_step('#FDAAB8', K, G, '02', 'Սուրճը եկել է<br>Եթովպիայից', 'Արաբիկա տեսակի ծառը սկզբում աճել է հենց այնտեղ։', 'globe', 3)
pl_c4 = pl_step(G, CR, PE, '03', 'Էսպրեսոն<br>եփելու եղանակ է', 'Դա հատիկի տեսակ չէ․ սուրճը եփվում է ճնշման տակ։', 'cup-love', 4)
pl_c5 = v1p(BL, CR, f'<div class="tag">ԿԱՐՈՒՍԵԼ · 5 / 5</div>{e("high-five",x=190,y=120,w=700)}<h1 style="left:72px;bottom:230px;font-size:124px">Պահիր ու<br>արի հյուր</h1><div class="cta" style="left:72px;bottom:72px;background:{CR};color:{K}">Գրել մեզ</div>')
pl_hours = v1p(CR, K, f'<div class="tag">ԱՇԽԱՏԱՆՔԱՅԻՆ ԺԱՄԵՐ</div><h1 style="left:72px;top:260px;font-size:150px">Դռները<br>բաց են</h1><div class="num" style="left:66px;top:640px;font-size:250px;color:{O}">8:00–22:00</div>{e("clock",x=600,y=900,w=430)}<div class="b" style="left:72px;bottom:72px">Ամեն օր</div>')
pl_tea = v1p(BL, CR, f'<div class="tag">ՆՈՐՈՒՅԹ</div>{e("teapot",x=170,y=130,w=740)}<h1 style="left:72px;bottom:150px;font-size:124px">Նոր թեյեր<br>ցուրտ օրերին</h1><div class="b" style="left:72px;bottom:72px">Չորս համ՝ դարչինից մինչև մասուր</div>')
pl_slow = v1p('#FDAAB8', K, f'<h1 style="left:72px;top:230px;font-size:150px">Մի շտապիր,<br>սուրճը<br>սպասում է</h1>{e("books-read",x=480,y=760,w=560)}<div class="b" style="left:72px;bottom:72px;width:420px">Տեղ կա և՛ կարդալու, և՛ լռելու համար</div>')
pl_ice = v1p(CR, K, f'<div class="tag">ԱՂԱՆԴԵՐ</div>{e("ice-cream",x=190,y=120,w=700)}<h1 style="left:72px;bottom:150px;font-size:120px">Պաղպաղակ՝<br>ամբողջ տարին</h1><div class="b" style="left:72px;bottom:72px">Տնական, երեք համով</div>')
pl_bye = v1p(G, CR, f'{e("hello",x=190,y=120,w=700)}<h1 style="left:72px;bottom:210px;font-size:124px">Բարի գալուստ<br>ամեն առավոտ</h1><div class="b" style="left:72px;bottom:72px">Օրինակ սրճարան · Երևան</div>')
PKL = 'pk-playful/'
page(PKL + 'grid', ['bahamas', 'bebas'], c1, [p1[0], p1[1], pl_cover, pl_hours, p1[4], pl_tea, pl_slow, pl_bye, pl_ice], dict(name='Խաղային · ցանց'), cols=3, zoom=1, pat=("'bahamas'", [1, 6]))
page(PKL + 'carousel', ['bahamas', 'bebas'], c1, [pl_cover, pl_c2, pl_c3, pl_c4, pl_c5], dict(name='Խաղային · կարուսել'), cols=5, zoom=1)

# ---------- Package 2 "Playful" as a full set: 20 templates in one style = 7 photo + 7 illustration + 6 simple (owner, 2026-11-28) ----------
# Same parts everywhere: flat colour fields, ArmBahamas headlines (no ք, ձ, և), Bebas numbers, sparkle stickers, round and arched shapes, pill button.
PINK = '#FDAAB8'; c1p = c1 + " .v1 img{position:absolute;object-fit:cover;display:block}"
def photos2(folder, names):   # only the owner's own photos (photos/jpg = her Photos folder)
    photos(folder, names)
im1 = lambda n, st: f'<img src="{n}.jpg" style="{st}">'
SP = lambda x, y, w, col, rot=0: f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{w}px;background:{col};transform:rotate({rot}deg);clip-path:polygon(50% 0,61% 39%,100% 50%,61% 61%,50% 100%,39% 61%,0 50%,39% 39%)"></div>'
AST = lambda x, y, w, col, rot=0: f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{w}px;transform:rotate({rot}deg)">' + ''.join(f'<div style="position:absolute;left:41%;top:0;width:18%;height:100%;border-radius:999px;background:{col};transform:rotate({r}deg)"></div>' for r in (0, 60, 120)) + '</div>'
BAR = lambda col: f'<div class="a" style="right:36px;bottom:30px;width:150px;height:44px;background:repeating-linear-gradient(90deg,{col} 0 5px,transparent 5px 9px,{col} 9px 12px,transparent 12px 19px)"></div>'
# 1. giant word, photo in a soft blob with a thick outline, ticket label
ph1 = v1p(O, CR, f'<h1 style="left:60px;top:70px;font-size:250px;line-height:1;white-space:nowrap">Նոր համ</h1>' + im1('p17', f'left:70px;top:330px;width:920px;height:730px;border:24px solid {BL};border-radius:46% 54% 42% 58% / 55% 44% 56% 45%;object-position:50% 30%')
         + f'<div class="a" style="left:330px;top:1000px;width:680px;height:250px;background:{PE};border-radius:30px;transform:rotate(-2deg)">{BAR(K)}<div style="position:absolute;left:36px;right:36px;top:150px;height:3px;background:{K}"></div></div>'
         + f'<h1 style="left:372px;top:1030px;font-size:64px;color:{K};transform:rotate(-2deg)">Դդմով լատե</h1><div class="b" style="left:374px;top:1168px;font-size:30px;color:{K};transform:rotate(-2deg)">Միայն այս աշնանը</div>')
ph2 = v1p(G, CR, f'<div class="a" style="left:196px;top:96px;width:688px;height:688px;border:10px solid {PE};border-radius:50%"></div>' + im1('p12', 'left:230px;top:130px;width:620px;height:620px;border-radius:50%;object-position:50% 60%') + SP(790, 620, 180, O, 10) + '<h1 style="left:72px;bottom:210px;font-size:118px">Թարմ բովված<br>ամեն առավոտ</h1><div class="b" style="left:72px;bottom:72px">Օրինակ սրճարան · Երևան</div>')
# 3. full-bleed photo, big rounded card with the headline and a window onto the same photo
ph3 = (f'<div class="p v1" style="color:{K}">' + im1('p19', 'left:0;top:0;width:1080px;height:1350px;object-position:60% 50%') + f'<div class="a" style="left:70px;top:90px;width:940px;height:1170px;background:{CR};border-radius:80px"></div>'
       + f'<h1 style="left:134px;top:170px;font-size:124px">Սեղանը<br>պատրաստ է</h1><div class="b" style="left:136px;top:500px;width:760px;font-size:42px">Ամրագրիր սեղան այս շաբաթավերջի համար</div>'
       + im1('p19', 'left:120px;top:690px;width:840px;height:510px;border-radius:56px;object-position:40% 55%') + f'<div class="cta" style="left:640px;top:650px;background:{G};color:{CR}">Ամրագրել</div></div>')
ph4 = v1p(CR, K, im1('p23', 'left:0;top:0;width:1080px;height:640px;border-radius:0 0 140px 140px;object-position:70% 60%') + f'<div class="tag" style="top:700px">ԱՇԽԱՏԱՆՔԱՅԻՆ ԺԱՄԵՐ</div><h1 style="left:72px;top:760px;font-size:104px">Արի հյուր</h1><div class="num" style="left:66px;top:940px;font-size:230px;color:{O}">8:00–22:00</div><div class="b" style="left:72px;bottom:72px">Ամեն օր</div>')
ph5 = v1p(PE, K, f'<div class="a" style="left:190px;top:150px;width:700px;height:700px;background:{O};border-radius:70px;transform:rotate(7deg)"></div>' + im1('p24', 'left:190px;top:150px;width:700px;height:700px;border-radius:70px;transform:rotate(-4deg);object-position:50% 30%') + SP(70, 90, 170, G, 14) + '<h1 style="left:72px;bottom:150px;font-size:110px">Մեր հյուրերը՝<br>մեր ուրախությունը</h1><div class="b" style="left:72px;bottom:72px">Շնորհակալ ենք, որ գալիս եք</div>')
ph6 = v1p(O, CR, '<div class="tag">ԱՌԱՋԱՐԿ</div><div class="num" style="left:60px;top:200px;font-size:470px">1+1</div><h1 style="left:72px;top:640px;font-size:96px">երկու սուրճ՝<br>մեկի գնով</h1>' + im1('p19', 'left:610px;top:830px;width:410px;height:410px;border-radius:50%;border:10px solid ' + CR + ';object-position:30% 50%') + f'<div class="cta" style="left:72px;bottom:72px;background:{CR};color:{K}">Արի հյուր</div>')
ph7 = v1p(BL, CR, im1('p21', 'left:80px;top:130px;width:520px;height:640px;border-radius:56px;transform:rotate(-5deg);object-position:40% 60%') + im1('p12', 'left:500px;top:280px;width:490px;height:560px;border-radius:56px;transform:rotate(5deg);object-position:50% 60%') + SP(850, 90, 160, PE, 10) + '<h1 style="left:72px;bottom:210px;font-size:112px">Տեղ՝ աշխատելու<br>ու հանգստանալու</h1><div class="b" style="left:72px;bottom:72px">Արագ Wi-Fi և լավ սուրճ</div>')
si1 = v1p(G, CR, SP(800, 120, 200, O, 12) + SP(110, 1010, 130, PE) + SP(880, 980, 90, PINK, 20) + '<h1 style="left:72px;top:330px;font-size:168px">Լավ օրը<br>սկսվում է<br>այստեղ</h1><div class="b" style="left:72px;bottom:72px">Օրինակ սրճարան · Երևան</div>')
# 16. hours as a poster: centred headline, big asterisks at the edges, speech label
si2 = v1p(BL, CR, AST(-170, 1010, 400, PE, 14) + AST(860, 30, 340, PE, 40) + f'<div class="tag">ԱՇԽԱՏԱՆՔԱՅԻՆ ԺԱՄԵՐ</div><h1 style="left:0;width:1080px;text-align:center;top:170px;font-size:150px">Դռները<br>բաց են</h1><div class="num" style="left:0;width:1080px;text-align:center;top:590px;font-size:250px">8:00–22:00</div>'
         f'<div class="a" style="left:190px;top:900px;width:700px;height:150px;background:{PE};border-radius:26px"></div><div class="a" style="left:490px;top:1040px;width:100px;height:70px;background:{PE};clip-path:polygon(0 0,100% 0,50% 100%)"></div><div class="b" style="left:190px;width:700px;text-align:center;top:944px;font-size:46px;font-weight:800;color:{K}">Ամեն օր, նաև կիրակի</div>'
         f'<div class="cta" style="right:72px;bottom:72px;background:{CR};color:{K}">Արի հյուր</div>')
si3 = v1p(BL, CR, f'<div class="a" style="left:80px;top:170px;width:920px;height:760px;background:{CR};border-radius:90px"></div><div class="a" style="left:190px;top:900px;width:150px;height:150px;background:{CR};clip-path:polygon(0 0,100% 0,0 100%)"></div><h1 style="left:150px;top:270px;font-size:104px;color:{K}">Այստեղ սուրճը<br>միշտ ժպիտով<br>է գալիս</h1><div class="b" style="left:150px;top:780px;color:{K}">Մեր հյուրի խոսքը</div><div class="b" style="left:72px;bottom:72px">Օրինակ կարծիք</div>')
it4 = lambda k, col, t: f'<div class="a" style="left:72px;top:{500 + 200 * k}px;width:136px;height:136px;border-radius:50%;background:{col};color:{CR};display:grid;place-items:center;font-family:bebas;font-size:84px;line-height:1;padding-top:8px;box-sizing:border-box">{k + 1}</div><h1 style="left:250px;top:{520 + 200 * k}px;font-size:76px">{t}</h1>'
si4 = v1p(CR, K, '<div class="tag">ՄԵՆՅՈՒ</div><h1 style="left:72px;top:190px;font-size:136px">Այս շաբաթ</h1>' + it4(0, O, 'Դդմով լատե') + it4(1, G, 'Դարչինով բուլկի') + it4(2, BL, 'Շոկոլադ') + f'<div class="cta" style="left:72px;bottom:72px;background:{K};color:{CR}">Արի հյուր</div>')
# 19. giant number on a colour disc with a ticket label
si5 = v1p(PE, K, f'<div class="a" style="left:-120px;top:60px;width:760px;height:760px;border-radius:50%;background:{O}"></div><div class="num" style="left:150px;top:150px;font-size:640px;color:{CR}">3</div>' + SP(820, 150, 190, G, 12) + '<h1 style="left:72px;top:860px;font-size:124px">պատճառ՝<br>գալու այսօր</h1>'
         f'<div class="a" style="left:590px;top:600px;width:430px;height:170px;background:{CR};border-radius:26px;transform:rotate(-3deg)">{BAR(K)}</div><div class="b" style="left:624px;top:626px;font-size:34px;font-weight:800;transform:rotate(-3deg)">Կարուսել · 1 / 5</div><div class="sw" style="right:auto;left:72px">Թերթիր →</div>')
si6 = v1p(O, CR, f'<div class="tag">ԼԱՎ ԼՈՒՐ</div><h1 style="left:72px;top:210px;font-size:116px">Այո, բաց է<br>կիրակի օրը</h1><div class="b" style="left:72px;top:520px">Ամեն շաբաթ, առանց բացառության</div><h1 data-bleed style="left:-30px;bottom:-20px;font-size:640px;line-height:1;color:{PE};white-space:nowrap">այո</h1>')
il10 = v1p(CR, K, f'<div class="tag">ՕՐԻՆԱԿ ՍՐՃԱՐԱՆ</div><div class="b" style="right:72px;top:58px;font-size:30px;font-weight:700">Երևան</div><h1 style="left:0;width:1080px;text-align:center;top:190px;font-size:112px">Լավ սուրճը<br><span style="color:{O}">մոտ է</span></h1>{e("coffee-hug",x=110,y=500,w=860)}')
SET2 = [ph1, ph2, ph3, ph4, ph5,   ph6, ph7, p1[0], p1[1], il10,   p1[4], pl_tea, pl_slow, pl_ice, si1,   si2, si3, si4, si5, si6]
photos2(V + PKL + 'set', ['p12', 'p17', 'p19', 'p21', 'p23', 'p24']); photos2(V + PKL + 'mix', ['p17', 'p19', 'p24'])
page(PKL + 'set', ['bahamas', 'bebas'], c1p, SET2, dict(name='Խաղային · 20 կաղապար', kinds=['photo'] * 7 + ['illustration'] * 7 + ['simple'] * 6), cols=5, zoom=1, pat=("'bahamas'", [15]))
page(PKL + 'mix', ['bahamas', 'bebas'], c1p, [ph1, p1[0], si1, si5, ph3, pl_tea, p1[4], si3, ph5], dict(name='Խաղային · խառը ցանց'), cols=3, zoom=1)
print('playful package built')

# ================= Full packages for the other four variants (9-post grid + 5-slide carousel each) =================
# ---- Clean line (Pack A, sample online shop) ----
def v2p(bg, fg, inner): return f'<div class="p v2" style="background:{bg};color:{fg}">{inner}</div>'
def cl_step(bg, fg, acc, num, title, body, illo, k, ia=None):
    return v2p(bg, fg, f'<div class="tag">ԿԱՐՈՒՍԵԼ · {k} / 5</div><div class="num" style="left:60px;top:190px;font-size:420px;color:{acc}">{num}</div><h1 style="left:72px;top:570px;font-size:180px">{title}</h1><div class="b" style="left:72px;top:770px;width:560px">{body}</div>{a(illo,600,880,430,acc=ia or MI)}')
cl_cover = v2p(CO, C2, f'<div class="tag">ԿԱՐՈՒՍԵԼ · 1 / 5</div><h1 style="left:72px;top:170px;font-size:205px">Ինչպես<br>պատվիրել<br>3 քայլով</h1>{a("phone-chat",580,870,450,ink="#F8F0E8",acc=IN)}<div class="sw" style="right:auto;left:72px">Թերթիր →</div>')
cl_c2 = cl_step(C2, IN, CO, '1', 'Գրիր մեզ', 'Instagram-ով կամ Telegram-ով։ Պատասխանում ենք արագ։', 'hello', 2)
cl_c3 = cl_step(MI, IN, CO, '2', 'Ընտրիր օրը', 'Ասա՝ երբ ես տանը, և մենք կհարմարվենք։', 'calendar', 3, ia=SU)
cl_c4 = cl_step(SU, IN, CO, '3', 'Ստացիր', 'Վճարիր տեղում՝ քարտով կամ կանխիկ։', 'card', 4, ia=C2)
cl_c5 = v2p(IN, C2, f'<div class="tag">ԿԱՐՈՒՍԵԼ · 5 / 5</div>{a("thumbs-up",250,110,580,ink="#F8F0E8",acc=CO)}<h1 style="left:72px;bottom:230px;font-size:190px">Սկսենք</h1><div class="cta" style="left:72px;bottom:72px;background:{SU};color:{IN}">Գրել մեզ</div>')
cl_gift = v2p(MI, IN, f'<div class="tag">ՆՎԵՐ</div>{a("gift",250,110,580,acc=CO)}<h1 style="left:72px;bottom:150px;font-size:170px">Փաթեթավորում<br>անվճար</h1><div class="b" style="left:72px;bottom:72px">Ասա՝ ում համար է, մնացածը մենք</div>')
cl_pay = v2p(C2, IN, f'<h1 style="left:72px;top:250px;font-size:200px">Վճարիր<br>քարտով<br><span style="color:{CO}">կամ կանխիկ</span></h1>{a("card",600,880,430,acc=MI)}<div class="b" style="left:72px;bottom:72px">Ինչպես քեզ հարմար է</div>')
cl_new = v2p(CO, C2, f'<div class="tag">ՆՈՐՈՒՅԹ</div>{a("bell",250,110,580,ink="#F8F0E8",acc=IN)}<h1 style="left:72px;bottom:150px;font-size:180px">Նոր ապրանք<br>ամեն ուրբաթ</h1><div class="b" style="left:72px;bottom:72px">Միացրու ծանուցումները</div>')
cl_map = v2p(IN, C2, f'<div class="tag">ԱՌԱՔՈՒՄ</div>{a("location",250,110,580,ink="#F8F0E8",acc=SU)}<h1 style="left:72px;bottom:150px;font-size:180px">Ամբողջ<br>Հայաստանում</h1><div class="b" style="left:72px;bottom:72px">Մարզեր՝ 2–3 օրում</div>')
page('pk-clean-line/grid', ['bebas'], c2, [p2[0], p2[1], cl_cover, p2[4], cl_gift, p2[5], cl_pay, cl_new, cl_map], dict(name='Մաքուր գծային · ցանց'), cols=3, zoom=1, pat=("'bebas'", [1, 6]))
page('pk-clean-line/carousel', ['bebas'], c2, [cl_cover, cl_c2, cl_c3, cl_c4, cl_c5], dict(name='Մաքուր գծային · կարուսել'), cols=5, zoom=1)

# ---------- Package 3 "Clean line" as a full set: 20 templates = 7 photo + 7 illustration + 6 simple (owner, 2026-11-28) ----------
# Same parts everywhere: Bebas capitals, flat fields, the soft colour blob and the three little rays that the line hands carry, pill button.
c2p = c2 + " .v2 img{position:absolute;object-fit:cover;display:block}"
im2 = lambda n, st: f'<img src="{n}.jpg" style="{st}">'
BLOB = lambda x, y, w, h, col, rot=0: f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{col};border-radius:62% 38% 55% 45% / 48% 60% 40% 52%;transform:rotate({rot}deg)"></div>'
RAYS = lambda x, y, col: f'<div class="a" style="left:{x}px;top:{y}px;width:120px;height:90px">' + ''.join(f'<div style="position:absolute;left:{l}px;top:{t}px;width:14px;height:54px;border-radius:7px;background:{col};transform:rotate({r}deg)"></div>' for l, t, r in ((14, 24, -38), (53, 6, 0), (92, 24, 38))) + '</div>'
# Photo templates as posters (owner's references, 2026-11-29): a giant capital headline that works together with the photo,
# a small spaced line above and below, a thick frame, a headline filled with the photo itself.
KICK = lambda t, y, col, extra='': f'<div class="b" style="left:0;width:1080px;text-align:center;top:{y}px;font-size:34px;font-weight:800;letter-spacing:.3em;color:{col};{extra}">{t}</div>'
TICKS = lambda y, col: f'<div class="a" style="left:330px;top:{y}px;width:420px;height:30px;background:repeating-linear-gradient(90deg,{col} 0 6px,transparent 6px 22px)"></div>'
# 1. giant headline, the photo climbs onto its last line
cph1 = v2p(IN, C2, KICK('ՄԵԾ ԶԵՂՉ', 78, SU) + '<h1 style="left:0;width:1080px;text-align:center;top:150px;font-size:330px;line-height:.93">Ամեն ինչ<br>զեղչով</h1>' + im2('p20', 'left:150px;top:810px;width:780px;height:340px;border-radius:26px;object-position:50% 42%')
           + f'<div class="b" style="left:0;width:1080px;text-align:center;top:1180px;font-size:42px;font-weight:800;color:{SU}">Մինչև −50%՝ այս շաբաթ</div>' + TICKS(1266, SU))
# 2. full photo, headline across the middle with stickers and a round badge
cph2 = (f'<div class="p v2" style="background:{IN};color:{C2}">' + im2('p02', 'left:0;top:0;width:1080px;height:1350px;object-position:45% 20%') + f'<div class="a" style="left:0;top:0;width:1080px;height:1350px;background:rgba(51,35,92,.42)"></div>'
        + KICK('Օրինակ խանութ', 430, C2, 'letter-spacing:.06em;font-size:38px') + AST(96, 470, 190, SU, 12) + '<h1 style="left:0;width:1080px;text-align:center;top:500px;font-size:260px;line-height:.93">Աշնան<br>հավաքածու</h1>'
        + f'<div class="a" style="left:800px;top:400px;width:190px;height:190px;border-radius:50%;background:{CO};transform:rotate(12deg)"></div><h1 data-deco style="left:800px;width:190px;text-align:center;top:446px;font-size:84px;line-height:1;transform:rotate(12deg)">−20%</h1>'
        + f'<div class="b" style="left:140px;width:800px;text-align:center;top:1090px;font-size:36px">Տարվա ամենամեծ զեղչը՝ այս շաբաթ</div><div class="cta" style="left:340px;width:400px;text-align:center;top:1190px;border-radius:0;background:{MI};color:{IN}">Գնել հիմա</div></div>')
# 3. thick frame, the headline sits on the frame's lower band
cph3 = (f'<div class="p v2" style="background:{IN};color:{IN}">' + im2('p10', 'left:0;top:0;width:1080px;height:1350px;object-position:50% 50%') + f'<div class="a" style="left:40px;top:40px;width:1000px;height:1270px;border:30px solid {SU}"></div><div class="a" style="left:40px;top:850px;width:1000px;height:460px;background:{SU}"></div>'
        + '<h1 style="left:92px;top:842px;font-size:230px;line-height:1;white-space:nowrap">Շարժվիր</h1><h1 data-r="984" style="left:96px;top:1094px;font-size:70px;line-height:1.1;white-space:nowrap">Հարմար հագուստ ամեն օրվա համար</h1>'
        + f'<div class="a" style="left:96px;top:1190px;width:888px;height:4px;background:{IN}"></div><div class="b" style="left:96px;top:1212px;font-size:34px">Նոր հավաքածուն արդեն կայքում է</div></div>')
# 4. paper, small words, a headline filled with the photo itself, the photo under it
cph4 = v2p(C2, IN, SP(60, 60, 70, IN) + SP(950, 60, 70, IN) + '<div class="b" style="left:92px;top:230px;font-size:34px;word-spacing:1.4em">Որակ Ոճ Հարմարավետություն</div><div class="b" style="left:92px;top:356px;font-size:52px;font-weight:500">Կառուցված է</div>'
           + "<h1 data-deco style=\"left:86px;top:404px;font-size:330px;line-height:1;white-space:nowrap;color:transparent;background:url('p20.jpg') 30% 78%/1500px auto;-webkit-background-clip:text;background-clip:text\">Շարժման</h1>"
           + im2('p20', 'left:92px;top:706px;width:896px;height:470px;object-position:50% 45%') + '<div class="b" style="left:92px;top:1200px;font-size:34px;font-weight:500">«Հաջողության հետևից չեմ վազում,<br>ամեն օր աշխատում եմ դրա համար»</div>')
# 5. header line with dividers, coloured giant headline, capital paragraph, photo, footer with a barcode
cph5 = v2p(C2, IN, f'<div class="b" style="left:0;width:1080px;text-align:center;top:70px;font-size:32px;font-weight:800;letter-spacing:.08em">ՕՐԱԳԻՐ &nbsp;│&nbsp; <span style="font-size:42px">11.2026</span> &nbsp;│&nbsp; ԹՈՂԱՐԿՈՒՄ 1</div>'
           + f'<h1 style="left:0;width:1080px;text-align:center;top:140px;font-size:340px;line-height:1.02;white-space:nowrap;color:{CO}">Նոր սեզոն</h1><div class="b" style="left:150px;width:780px;text-align:center;top:520px;font-size:30px;font-weight:700;letter-spacing:.08em;line-height:1.45;text-transform:uppercase">Լինում է պահ, երբ ամեն ինչ փոխվում է։ Կասկածը անցնում է, և մնում է միայն առաջ գնալը։</div>'
           + im2('p14', 'left:100px;top:690px;width:880px;height:500px;object-position:50% 60%') + '<div class="b" style="left:100px;top:1238px;font-size:30px;font-weight:800;letter-spacing:.06em">ՔԱՅԼ ԱՐԱ</div>'
           + f'<div class="a" style="left:400px;top:1226px;width:280px;height:64px;background:repeating-linear-gradient(90deg,{IN} 0 6px,transparent 6px 10px,{IN} 10px 13px,transparent 13px 21px)"></div><div class="b" style="right:100px;top:1238px;font-size:30px;font-weight:800;letter-spacing:.06em">ՄԻԱՑԻՐ</div>')
# 6. offer as a poster: giant number, round photo climbing onto it
cph6 = v2p(CO, C2, KICK('ԱՌԱՋԱՐԿ', 78, C2) + f'<div class="num" style="left:0;width:1080px;text-align:center;top:190px;font-size:620px;color:{SU}">1+1</div>' + BLOB(300, 590, 500, 480, IN, 10) + im2('p13', 'left:340px;top:625px;width:420px;height:420px;border-radius:50%;object-position:50% 50%')
           + '<h1 style="left:0;width:1080px;text-align:center;top:1080px;font-size:120px;line-height:1.05">երկրորդ իրը՝ նվեր</h1>' + TICKS(1262, C2))
# 7. frame in another colour with a light headline
cph7 = (f'<div class="p v2" style="background:{IN};color:{C2}">' + im2('p15', 'left:0;top:0;width:1080px;height:1350px;object-position:50% 15%') + f'<div class="a" style="left:40px;top:40px;width:1000px;height:1270px;border:30px solid {CO}"></div><div class="a" style="left:40px;top:900px;width:1000px;height:410px;background:{CO}"></div>'
        + '<h1 data-r="988" style="left:92px;top:908px;font-size:190px;line-height:1;white-space:nowrap">Քաղաքի ռիթմով</h1>' + f'<div class="a" style="left:96px;top:1110px;width:888px;height:4px;background:{C2}"></div><div class="b" style="left:96px;top:1134px;font-size:36px;width:880px">Օրինակ խանութ · առցանց<br>Առաքում ամբողջ Հայաստանում</div></div>')
cs1 = v2p(MI, IN, RAYS(880, 110, CO) + f'<h1 style="left:72px;top:250px;font-size:230px">Լավ իրը<br>երկար է<br><span style="color:{CO}">ծառայում</span></h1><div class="b" style="left:72px;bottom:72px">Օրինակ խանութ · առցանց</div>')
cs2 = v2p(IN, C2, f'<div class="tag">ԱՇԽԱՏԱՆՔԱՅԻՆ ԺԱՄԵՐ</div><h1 style="left:72px;top:230px;font-size:180px">Պատվերներ<br>ընդունում ենք</h1><div class="num" style="left:60px;top:760px;font-size:300px;color:{SU};white-space:nowrap">10:00–20:00</div><div class="b" style="left:72px;bottom:72px">Ամեն օր</div>')
row3 = lambda k, t, b_: f'<div class="num" style="left:60px;top:{250 + 330 * k}px;font-size:260px;color:{CO}">{k + 1}</div><h1 style="left:250px;top:{238 + 330 * k}px;font-size:130px">{t}</h1><div class="b" style="left:252px;top:{390 + 330 * k}px;width:720px">{b_}</div>'
cs3 = v2p(C2, IN, '<div class="tag">ԻՆՉՊԵՍ ՊԱՏՎԻՐԵԼ</div>' + row3(0, 'Գրիր մեզ', 'Instagram-ով կամ Telegram-ով') + row3(1, 'Ընտրիր օրը', 'Կհարմարվենք քեզ') + row3(2, 'Ստացիր', 'Վճարիր տեղում'))
cs4 = v2p(SU, IN, f'<h1 data-deco style="left:60px;top:130px;font-size:380px;line-height:1;color:{C2};font-family:Noto Sans Armenian,sans-serif;font-weight:800">«</h1><h1 style="left:72px;top:450px;font-size:150px">Պատվերը եկավ<br>հենց նույն օրը,<br>շնորհակալ եմ</h1><div class="b" style="left:72px;bottom:72px">Օրինակ կարծիք</div>')
cs5 = v2p(CO, C2, f'<div class="tag">ԱՌԱՔՈՒՄ</div><div class="num" style="left:50px;top:200px;font-size:760px;color:{SU}">24</div><h1 style="left:72px;top:880px;font-size:170px">ժամում՝<br>քո դռան մոտ</h1>')
cs6 = (f'<div class="p v2" style="background:{MI};color:{IN}"><div class="a" style="left:0;top:0;width:1080px;height:640px;background:{IN}"></div><div class="tag" style="color:{C2}">ԵԹԵ</div><h1 style="left:72px;top:210px;font-size:270px;color:{C2}">Չսազեց</h1>'
       f'<div class="tag" style="top:704px">ԱՊԱ</div><h1 style="left:72px;top:770px;font-size:200px">Կփոխենք<br>անվճար</h1><div class="b" style="left:72px;bottom:72px">14 օրվա ընթացքում</div></div>')
SET3 = [cph1, cph2, cph3, cph4, cph5,   cph6, cph7, p2[0], p2[1], cl_cover,   p2[4], cl_gift, cl_new, cl_map, cs1,   cs2, cs3, cs4, cs5, cs6]
photos('%spk-clean-line/set' % V, ['p01', 'p02', 'p10', 'p13', 'p14', 'p15', 'p20']); photos('%spk-clean-line/mix' % V, ['p02', 'p14', 'p20'])
page('pk-clean-line/set', ['bebas'], c2p, SET3, dict(name='Մաքուր գիծ · 20 կաղապար', kinds=['photo'] * 7 + ['illustration'] * 7 + ['simple'] * 6), cols=5, zoom=1, pat=("'bebas'", [15]))
page('pk-clean-line/mix', ['bebas'], c2p, [cph1, p2[0], cs1, cs5, cph2, cl_gift, p2[4], cs3, cph5], dict(name='Մաքուր գիծ · խառը ցանց'), cols=3, zoom=1)

# ---- Earthy (Pack C, sample salon) ----
def v3p(bg, fg, inner): return f'<div class="p v3" style="background:{bg};color:{fg}">{inner}</div>'
def ea_step(bg, fg, acc, num, title, body, illo, k):
    return v3p(bg, fg, f'<div class="tag">ԿԱՐՈՒՍԵԼ · {k} / 5</div><div class="num" style="left:72px;top:190px;font-size:230px;color:{acc}">{num}</div><h1 style="left:72px;top:470px;font-size:86px">{title}</h1><div class="b" style="left:72px;top:620px;width:600px">{body}</div>{c(illo,500,760,560)}')
ea_cover = v3p(W, BR, f'<div class="tag">ԿԱՐՈՒՍԵԼ · 1 / 5</div><h1 style="left:72px;top:190px;font-size:98px">Մազերի<br>խնամքը<br>ձմռանը</h1><div class="b" style="left:72px;top:590px;color:{TE}">3 պարզ խորհուրդ</div>{c("makeup",430,640,640)}<div class="sw" style="right:auto;left:72px">Թերթիր →</div>')
ea_c2 = ea_step(CRM, BR, TE, '01', 'Գոլ ջուր', 'Շատ տաք ջուրը չորացնում է մազը։ Լվա գոլ ջրով։', 'hello', 2)
ea_c3 = ea_step(W, BR, TE, '02', 'Խոնավացրու', 'Շաբաթը մեկ անգամ դիմակ՝ ծայրերից մինչև մեջտեղը։', 'plant', 3)
ea_c4 = ea_step(CRM, BR, TE, '03', 'Կտրիր ծայրերը', 'Երկու ամիսը մեկ, որ մազը չճեղքվի։', 'hairdresser', 4)
ea_c5 = v3p(TE, W, f'<div class="tag">ԿԱՐՈՒՍԵԼ · 5 / 5</div>{c("phone",170,120,740)}<h1 style="left:72px;bottom:250px;font-size:96px">Գրանցվիր խնամքի</h1><div class="b" style="left:72px;bottom:176px">Կընտրենք քո մազին սազողը</div><div class="cta" style="left:72px;bottom:64px;background:{W};color:{TE}">Գրել մեզ</div>')
ea_rev = v3p(CRM, BR, f'<div class="tag">ԿԱՐԾԻՔՆԵՐ</div>{c("review",150,120,780)}<h1 style="left:72px;bottom:140px;font-size:90px">Ձեր կարծիքը<br>կարևոր է</h1><div class="b" style="left:72px;bottom:68px">Գրեք մեզ այցից հետո</div>')
ea_time = v3p(TE, W, f'<div class="fr" style="inset:48px;border-color:{W}"></div><h1 data-r="970" style="left:110px;top:430px;font-size:92px">Քեզ համար<br>ժամանակ<br>գտիր</h1><div class="b" style="left:110px;bottom:120px">Օրինակ սրահ</div>')
ea_wel = v3p(SG, W, f'<div class="tag">ԲԱՐԻ ԳԱԼՈՒՍՏ</div>{c("hello",170,110,740)}<h1 style="left:72px;bottom:140px;font-size:92px">Սպասում ենք<br>ձեզ</h1><div class="b" style="left:72px;bottom:68px">Երկուշաբթիից շաբաթ</div>')
page('pk-earthy/grid', ['olive'], c3, [p3[0], p3[1], ea_cover, p3[4], p3[5], ea_rev, ea_time, ea_wel, ea_c3], dict(name='Հողագույն · ցանց'), cols=3, zoom=1, pat=("'olive'", [1, 6]))
page('pk-earthy/carousel', ['olive'], c3, [ea_cover, ea_c2, ea_c3, ea_c4, ea_c5], dict(name='Հողագույն · կարուսել'), cols=5, zoom=1)

# ---------- Package 4 "Earthy" as a full set: 20 templates = 7 photo (poster form) + 7 illustration + 6 simple (owner, 2026-11-29) ----------
# Same parts everywhere: Armenian Olive capitals (double line), thin 3px frames with 28px corners, arches, warm flat fields.
c3p = c3 + " .v3 img{position:absolute;object-fit:cover;display:block}"
im3 = lambda n, st: f'<img src="{n}.jpg" style="{st}">'
ep1 = v3p(TE, W, KICK('ՆՈՐ ՍԵԶՈՆ', 78, W) + '<h1 style="left:0;width:1080px;text-align:center;top:150px;font-size:150px;line-height:1.1">Խնամքի<br>ժամանակ</h1>' + im3('p13', 'left:240px;top:520px;width:600px;height:620px;border-radius:300px 300px 28px 28px;object-position:50% 50%')
          + '<div class="b" style="left:0;width:1080px;text-align:center;top:1170px;font-size:40px">Գրանցումը բաց է</div>' + TICKS(1262, W))
ep2 = (f'<div class="p v3" style="background:{BR};color:{W}">' + im3('p18', 'left:0;top:0;width:1080px;height:1350px;object-position:50% 50%') + '<div class="a" style="left:0;top:0;width:1080px;height:1350px;background:rgba(0,0,0,.34)"></div>'
       + KICK('Օրինակ սրահ', 420, W, 'letter-spacing:.06em;font-size:38px') + '<h1 style="left:0;width:1080px;text-align:center;top:490px;font-size:128px;line-height:1.1">Բնական<br>գեղեցկություն</h1>'
       + f'<div class="a" style="left:800px;top:250px;width:200px;height:200px;border-radius:50%;background:{SA};transform:rotate(10deg)"></div><div class="b" style="left:800px;width:200px;text-align:center;top:300px;font-size:64px;font-weight:800;line-height:1;color:{BR};transform:rotate(10deg)">20%<div style="font-size:30px;margin-top:6px">զեղչ</div></div>'
       + f'<div class="b" style="left:140px;width:800px;text-align:center;top:860px;font-size:38px">Առաջին այցի համար՝ ամբողջ ամիս</div><div class="cta" style="left:340px;width:400px;text-align:center;top:980px;border-radius:0;background:{W};color:{BR}">Գրանցվել</div></div>')
ep3 = (f'<div class="p v3" style="background:{BR};color:{BR}">' + im3('p09', 'left:0;top:0;width:1080px;height:1350px;object-position:50% 40%') + f'<div class="a" style="left:40px;top:40px;width:1000px;height:1270px;border:26px solid {CRM};border-radius:28px"></div><div class="a" style="left:40px;top:880px;width:1000px;height:430px;background:{CRM};border-radius:0 0 28px 28px"></div>'
       + '<h1 data-r="984" style="left:96px;top:910px;font-size:118px;line-height:1;white-space:nowrap">Քո ժամանակը</h1>' + f'<div class="a" style="left:96px;top:1080px;width:888px;height:3px;background:{BR}"></div><div class="b" style="left:96px;top:1104px;width:880px">Մեկ ժամ միայն քեզ համար։<br>Գրիր մեզ՝ կպահենք ժամը։</div></div>')
ep4 = v3p(W, BR, SP(60, 60, 70, BR) + SP(950, 60, 70, BR) + '<div class="b" style="left:0;width:1080px;text-align:center;top:74px;font-size:34px;word-spacing:1.2em">Մազեր Դեմք Ձեռքեր</div>' + f'<div class="a" style="left:216px;top:176px;width:648px;height:760px;border:3px solid {BR};border-radius:324px 324px 28px 28px"></div>'
          + im3('p21', 'left:240px;top:200px;width:600px;height:712px;border-radius:300px 300px 20px 20px;object-position:40% 60%') + '<h1 style="left:0;width:1080px;text-align:center;top:960px;font-size:118px;line-height:1.1">Հարմար<br>անկյուն</h1><div class="b" style="left:0;width:1080px;text-align:center;top:1236px">Օրինակ սրահ · Երևան</div>')
ep5 = v3p(CRM, BR, '<div class="b" style="left:0;width:1080px;text-align:center;top:70px;font-size:32px;font-weight:800;letter-spacing:.08em">ՕՐԱԳԻՐ &nbsp;│&nbsp; <span style="font-size:42px">11.2026</span> &nbsp;│&nbsp; ԹՈՂԱՐԿՈՒՄ 1</div>'
          + f'<h1 style="left:0;width:1080px;text-align:center;top:150px;font-size:150px;line-height:1.1;white-space:nowrap;color:{TE}">Նոր սեզոն</h1><div class="b" style="left:150px;width:780px;text-align:center;top:370px;font-size:30px;font-weight:700;letter-spacing:.08em;line-height:1.45;text-transform:uppercase">Աշնանը մազը և մաշկը ուրիշ խնամք են ուզում։ Պատմում ենք՝ ինչից սկսել։</div>'
          + im3('p22', 'left:100px;top:560px;width:880px;height:620px;border-radius:28px;object-position:50% 60%') + '<div class="b" style="left:100px;top:1238px;font-size:30px;font-weight:800;letter-spacing:.06em">ԿԱՐԴԱ</div>'
          + f'<div class="a" style="left:400px;top:1226px;width:280px;height:64px;background:repeating-linear-gradient(90deg,{BR} 0 6px,transparent 6px 10px,{BR} 10px 13px,transparent 13px 21px)"></div><div class="b" style="right:100px;top:1238px;font-size:30px;font-weight:800;letter-spacing:.06em">ՊԱՀԻՐ</div>')
ep6 = v3p(SG, W, KICK('ԱՌԱՋԱՐԿ', 78, W) + '<div class="num" style="left:0;width:1080px;text-align:center;top:170px;font-size:360px">20%</div>' + f'<div class="a" style="left:316px;top:536px;width:448px;height:448px;border:3px solid {W};border-radius:50%"></div>' + im3('p12', 'left:340px;top:560px;width:400px;height:400px;border-radius:50%;object-position:50% 60%')
          + '<h1 style="left:0;width:1080px;text-align:center;top:1030px;font-size:96px;line-height:1.1">առաջին այցին</h1>' + TICKS(1262, W))
ep7 = (f'<div class="p v3" style="background:{BR};color:{W}">' + im3('p24', 'left:0;top:0;width:1080px;height:1350px;object-position:50% 30%') + f'<div class="a" style="left:40px;top:40px;width:1000px;height:1270px;border:26px solid {TE};border-radius:28px"></div><div class="a" style="left:40px;top:900px;width:1000px;height:410px;background:{TE};border-radius:0 0 28px 28px"></div>'
       + '<h1 data-r="984" style="left:96px;top:930px;font-size:112px;line-height:1;white-space:nowrap">Մեր ձեռքերը</h1>' + f'<div class="a" style="left:96px;top:1090px;width:888px;height:3px;background:{W}"></div><div class="b" style="left:96px;top:1114px;width:880px">Ամեն մանրուք արվում է ուշադիր։<br>Օրինակ սրահ · Երևան</div></div>')
es1 = v3p(BR, W, f'<div class="tag">ԱՇԽԱՏԱՆՔԱՅԻՆ ԺԱՄԵՐ</div><h1 style="left:72px;top:230px;font-size:110px">Սպասում<br>ենք ձեզ</h1><div class="num" style="left:72px;top:640px;font-size:150px;color:{SA};white-space:nowrap">10:00–20:00</div><div class="b" style="left:72px;top:860px">Երկուշաբթիից շաբաթ</div><div class="cta" style="left:72px;bottom:64px;background:{W};color:{BR}">Գրանցվել</div>')
erow = lambda k, t, b_: f'<div class="num" style="left:72px;top:{300 + 310 * k}px;font-size:150px;color:{TE}">0{k + 1}</div><h1 style="left:330px;top:{300 + 310 * k}px;font-size:76px">{t}</h1><div class="b" style="left:332px;top:{410 + 310 * k}px;width:660px;font-size:34px">{b_}</div>'
es2 = v3p(CRM, BR, '<div class="tag">ԻՆՉՊԵՍ ԳՐԱՆՑՎԵԼ</div>' + erow(0, 'Գրիր մեզ', 'Instagram-ով կամ Telegram-ով') + erow(1, 'Ընտրիր ժամը', 'Կառաջարկենք ազատ ժամերը') + erow(2, 'Արի', 'Սպասում ենք քեզ'))
es3 = v3p(SA, BR, f'<div class="tag">ԿԱՐՈՒՍԵԼ · 1 / 5</div><div class="num" style="left:66px;top:200px;font-size:620px;color:{W}">3</div><h1 style="left:72px;top:820px;font-size:104px">պատճառ՝<br>գալու այսօր</h1><div class="sw" style="right:auto;left:72px">Թերթիր →</div>')
es4 = v3p(W, BR, f'<div class="fr" style="inset:48px"></div><div class="tag" style="left:110px;top:104px">ԿԱՐԾԻՔ</div><h1 data-deco style="left:104px;top:190px;font-size:300px;line-height:1;color:{SG};font-family:Noto Sans Armenian,sans-serif;font-weight:800">«</h1><h1 data-r="970" style="left:110px;top:500px;font-size:78px">Դուրս եկա<br>ուրիշ մարդ,<br>շնորհակալ եմ</h1><div class="b" style="left:110px;bottom:120px">Օրինակ կարծիք</div>')
SET4 = [ep1, ep2, ep3, ep4, ep5,   ep6, ep7, p3[0], ea_cover, p3[4],   p3[5], ea_rev, ea_wel, ea_c3, p3[1],   ea_time, es1, es2, es3, es4]
photos('%spk-earthy/set' % V, ['p09', 'p12', 'p13', 'p18', 'p21', 'p22', 'p24']); photos('%spk-earthy/mix' % V, ['p09', 'p13', 'p22'])
page('pk-earthy/set', ['olive'], c3p, SET4, dict(name='Հողագույն · 20 կաղապար', kinds=['photo'] * 7 + ['illustration'] * 7 + ['simple'] * 6), cols=5, zoom=1, pat=("'olive'", [16]))
page('pk-earthy/mix', ['olive'], c3p, [ep1, p3[0], p3[1], es3, ep3, p3[4], ea_rev, es2, ep5], dict(name='Հողագույն · խառը ցանց'), cols=3, zoom=1)

# ---- Characters (Pack D, sample flower and gift shop) ----
def v5p(bg, fg, inner): return f'<div class="p v5" style="background:{bg};color:{fg}">{inner}</div>'
def ch_step(bg, fg, acc, ring, num, title, body, who, k):
    return v5p(bg, fg, f'<div class="tag">ԿԱՐՈՒՍԵԼ · {k} / 5</div><div class="num" style="left:66px;top:180px;font-size:330px;color:{acc}">{num}</div><h1 style="left:72px;top:510px;font-size:150px">{title}</h1><div class="b" style="left:72px;top:690px;width:620px">{body}</div><div class="o" style="left:520px;top:800px;width:500px;height:500px;background:{ring}"></div>{ch(who,490,770,560)}')
ch_cover = p5[2]
ch_c2 = ch_step(CR5, TL, CO5, MU, '01', 'Սկսիր գույնից', 'Ընտրիր մեկ գլխավոր գույն և երկու հանգիստ երանգ։', 'gardener', 2)
ch_c3 = ch_step(MU, TL, CR5, CR5, '02', 'Ընտրիր չափը', 'Փոքր փունջը հարմար է սեղանին, մեծը՝ տոնին։', 'gift', 3)
ch_c4 = ch_step(CR5, TL, DE, CO5, '03', 'Պատվիրիր շուտ', 'Մեկ օր առաջ, որ ծաղիկները թարմ լինեն։', 'customer', 4)
ch_c5 = v5p(TL, CR5, f'<div class="tag">ԿԱՐՈՒՍԵԼ · 5 / 5</div><div class="o" style="left:210px;top:120px;width:660px;height:660px;background:{MU}"></div>{ch("thumbs-up",190,110,700)}<h1 style="left:72px;bottom:230px;font-size:170px">Պատվիրիր այսօր</h1><div class="cta" style="left:72px;bottom:72px;background:{CR5};color:{TL}">Գրել մեզ</div>')
ch_del = v5p(CO5, TL, f'<div class="tag">ԱՌԱՔՈՒՄ</div><div class="o" style="left:210px;top:120px;width:660px;height:660px;background:{CR5}"></div>{ch("courier",190,110,700)}<h1 style="left:72px;bottom:150px;font-size:160px">Առաքում<br>նույն օրը</h1><div class="b" style="left:72px;bottom:72px">Երևանում՝ մինչև 20:00</div>')
ch_new = v5p(DE, CR5, f'<div class="tag">ՄԵՐ ԹԻՄԸ</div><div class="o" style="left:210px;top:120px;width:660px;height:660px;background:{MU}"></div>{ch("hairdresser",190,110,700)}<h1 style="left:72px;bottom:150px;font-size:160px">Նոր վարպետ<br>մեր թիմում</h1><div class="b" style="left:72px;bottom:72px">Ծանոթացեք այս շաբաթ</div>')
ch_thx = v5p(MU, TL, f'<h1 style="left:72px;top:230px;font-size:210px">Շնորհակալ<br>ենք</h1><div class="b" style="left:72px;top:690px;width:520px">Ամեն պատվեր մեզ համար կարևոր է</div><div class="o" style="left:500px;top:780px;width:520px;height:520px;background:{CR5}"></div>{ch("florist",470,750,580)}')
d5g, d5c = V + 'pk-characters/grid', V + 'pk-characters/carousel'
for dd in (d5g, d5c):
    os.makedirs(dd, exist_ok=True)
    for n in ['barista', 'florist', 'gardener', 'gift', 'waiter', 'hairdresser', 'courier', 'reception', 'customer', 'thumbs-up']:
        Image.open(f'{L}illustrations/hf-d/png/{n}.png').resize((900, 900), Image.LANCZOS).save(f'{dd}/{n}.png')
page('pk-characters/grid', ['artsakh'], c5, [p5[0], p5[1], ch_cover, ch_del, p5[5], p5[4], ch_thx, ch_new, ch_c2], dict(name='Կերպարներով · ցանց'), cols=3, zoom=1, pat=("'artsakh'", [1, 6]))
page('pk-characters/carousel', ['artsakh'], c5, [ch_cover, ch_c2, ch_c3, ch_c4, ch_c5], dict(name='Կերպարներով · կարուսել'), cols=5, zoom=1)
# ---------- Package 5 "Characters" as a full set: 20 templates = 7 photo (poster form) + 7 illustration + 6 simple (owner, 2026-11-29) ----------
# Same parts everywhere: Artsakh capitals (English from Squada One), round fields behind the characters, round photos with a ring, flat warm colours.
c5p = c5 + " .v5 img.ph{object-fit:cover}"
im5 = lambda n, st: f'<img class="ph" src="{n}.jpg" style="{st}">'
RING = lambda x, y, w, col: f'<div class="o" style="left:{x}px;top:{y}px;width:{w}px;height:{w}px;background:{col}"></div>'
kp1 = v5p(DE, CR5, KICK('ՆՈՐ ՀԱՎԱՔԱԾՈՒ', 78, MU) + '<h1 style="left:0;width:1080px;text-align:center;top:150px;font-size:270px;line-height:.9">Աշնան<br>ծաղիկներ</h1>' + RING(250, 610, 580, MU) + im5('p18', 'left:280px;top:640px;width:520px;height:520px;border-radius:50%;object-position:50% 60%')
          + f'<div class="b" style="left:0;width:1080px;text-align:center;top:1196px;font-size:40px;font-weight:800;color:{MU}">Թարմ փնջեր՝ ամեն առավոտ</div>' + TICKS(1276, MU))
kp2 = (f'<div class="p v5" style="background:{TL};color:{CR5}">' + im5('p09', 'left:0;top:0;width:1080px;height:1350px;object-position:50% 40%') + '<div class="a" style="left:0;top:0;width:1080px;height:1350px;background:rgba(0,0,0,.36)"></div>'
       + KICK('Օրինակ խանութ', 420, CR5, 'letter-spacing:.06em;font-size:38px') + '<h1 style="left:0;width:1080px;text-align:center;top:490px;font-size:270px;line-height:.9">Նվիրիր<br>ժպիտ</h1>'
       + RING(800, 240, 200, CO5) + f'<div class="b" style="left:800px;width:200px;text-align:center;top:300px;font-size:64px;font-weight:800;line-height:1;color:{TL};transform:rotate(10deg)">10%<div style="font-size:30px;margin-top:6px">զեղչ</div></div>'
       + f'<div class="b" style="left:140px;width:800px;text-align:center;top:1040px;font-size:38px">Առաջին պատվերի համար</div><div class="cta" style="left:340px;width:400px;text-align:center;top:1150px;border-radius:0;background:{MU};color:{TL}">Պատվիրել</div></div>')
kp3 = (f'<div class="p v5" style="background:{TL};color:{TL}">' + im5('p16', 'left:0;top:0;width:1080px;height:1350px;object-position:45% 30%') + f'<div class="a" style="left:40px;top:40px;width:1000px;height:1270px;border:30px solid {MU}"></div><div class="a" style="left:40px;top:860px;width:1000px;height:450px;background:{MU}"></div>'
       + '<h1 style="left:92px;top:880px;font-size:230px;line-height:1;white-space:nowrap">Միասին</h1>' + f'<div class="a" style="left:96px;top:1110px;width:888px;height:4px;background:{TL}"></div><div class="b" style="left:96px;top:1134px;width:880px;font-size:36px">Ընտրեք նվերը երկուսով։<br>Կօգնենք հավաքել փունջը։</div></div>')
kp4 = v5p(CR5, TL, SP(60, 60, 70, TL) + SP(950, 60, 70, TL) + '<div class="b" style="left:92px;top:230px;font-size:34px;word-spacing:1.4em">Ծաղիկներ Նվերներ Առաքում</div><div class="b" style="left:92px;top:356px;font-size:52px;font-weight:500">Հավաքված է</div>'
          + "<h1 data-deco style=\"left:86px;top:414px;font-size:330px;line-height:1;white-space:nowrap;color:transparent;background:url('p18.jpg') 50% 70%/1300px auto;-webkit-background-clip:text;background-clip:text\">Սիրով</h1>"
          + im5('p18', 'left:92px;top:736px;width:896px;height:440px;object-position:50% 70%') + '<div class="b" style="left:92px;top:1204px;font-size:34px;font-weight:500">Ամեն փունջ հավաքում ենք ձեռքով,<br>հենց պատվերի օրը։</div>')
kp5 = v5p(CR5, TL, '<div class="b" style="left:0;width:1080px;text-align:center;top:70px;font-size:32px;font-weight:800;letter-spacing:.08em">ՕՐԱԳԻՐ &nbsp;│&nbsp; <span style="font-size:42px">11.2026</span> &nbsp;│&nbsp; ԹՈՂԱՐԿՈՒՄ 1</div>'
          + f'<h1 style="left:0;width:1080px;text-align:center;top:150px;font-size:300px;line-height:1;white-space:nowrap;color:{CO5}">Նոր սեզոն</h1><div class="b" style="left:150px;width:780px;text-align:center;top:500px;font-size:30px;font-weight:700;letter-spacing:.08em;line-height:1.45;text-transform:uppercase">Աշնան գույները արդեն խանութում են։ Պատմում ենք՝ ինչ ընտրել այս ամիս։</div>'
          + im5('p23', 'left:100px;top:680px;width:880px;height:500px;object-position:70% 60%') + '<div class="b" style="left:100px;top:1238px;font-size:30px;font-weight:800;letter-spacing:.06em">ԿԱՐԴԱ</div>'
          + f'<div class="a" style="left:400px;top:1226px;width:280px;height:64px;background:repeating-linear-gradient(90deg,{TL} 0 6px,transparent 6px 10px,{TL} 10px 13px,transparent 13px 21px)"></div><div class="b" style="right:100px;top:1238px;font-size:30px;font-weight:800;letter-spacing:.06em">ՊԱՀԻՐ</div>')
kp6 = v5p(CO5, TL, KICK('ԱՌԱՋԱՐԿ', 78, TL) + f'<div class="num" style="left:0;width:1080px;text-align:center;top:190px;font-size:520px;color:{CR5}">1+1</div>' + RING(300, 600, 480, TL) + im5('p12', 'left:330px;top:630px;width:420px;height:420px;border-radius:50%;object-position:50% 60%')
          + '<h1 style="left:0;width:1080px;text-align:center;top:1100px;font-size:120px;line-height:1.05">երկրորդ սուրճը՝ նվեր</h1>' + TICKS(1270, TL))
kp7 = (f'<div class="p v5" style="background:{TL};color:{CR5}">' + im5('p13', 'left:0;top:0;width:1080px;height:1350px;object-position:50% 50%') + f'<div class="a" style="left:40px;top:40px;width:1000px;height:1270px;border:30px solid {DE}"></div><div class="a" style="left:40px;top:900px;width:1000px;height:410px;background:{DE}"></div>'
       + '<h1 data-r="988" style="left:92px;top:916px;font-size:190px;line-height:1;white-space:nowrap">Ձեռքով արված</h1>' + f'<div class="a" style="left:96px;top:1120px;width:888px;height:4px;background:{CR5}"></div><div class="b" style="left:96px;top:1144px;font-size:36px;width:880px">Օրինակ խանութ · Երևան</div></div>')
ks1 = v5p(MU, TL, '<h1 style="left:72px;top:230px;font-size:250px">Ամեն օր<br>թարմ<br>ծաղիկներ</h1><div class="b" style="left:72px;bottom:72px">Օրինակ խանութ · Երևան</div>')
ks2 = v5p(TL, CR5, f'<div class="tag">ԱՇԽԱՏԱՆՔԱՅԻՆ ԺԱՄԵՐ</div><h1 style="left:72px;top:230px;font-size:230px;white-space:nowrap">Սպասում ենք</h1><div class="num" style="left:66px;top:560px;font-size:260px;color:{MU};white-space:nowrap">9:00–21:00</div><div class="b" style="left:72px;top:820px">Ամեն օր, նաև կիրակի</div><div class="cta" style="left:72px;bottom:72px;background:{CR5};color:{TL}">Գրել մեզ</div>')
krow = lambda k, t, b_: f'<div class="num" style="left:66px;top:{270 + 320 * k}px;font-size:230px;color:{CO5}">0{k + 1}</div><h1 style="left:330px;top:{262 + 320 * k}px;font-size:130px;white-space:nowrap">{t}</h1><div class="b" style="left:332px;top:{410 + 320 * k}px;width:660px;font-size:34px">{b_}</div>'
ks3 = v5p(CR5, TL, '<div class="tag">ԻՆՉՊԵՍ ՊԱՏՎԻՐԵԼ</div>' + krow(0, 'Գրիր մեզ', 'Instagram-ով կամ Telegram-ով') + krow(1, 'Ընտրիր փունջը', 'Կուղարկենք նկարները') + krow(2, 'Ստացիր', 'Առաքում նույն օրը'))
ks4 = v5p(DE, CR5, f'<h1 data-deco style="left:60px;top:130px;font-size:380px;line-height:1;color:{MU};font-family:Noto Sans Armenian,sans-serif;font-weight:800">«</h1><h1 style="left:72px;top:470px;font-size:170px">Փունջը եկավ<br>ճիշտ ժամին,<br>շնորհակալ եմ</h1><div class="b" style="left:72px;bottom:72px">Օրինակ կարծիք</div>')
ks5 = v5p(CO5, TL, f'<div class="tag">ԿԱՐՈՒՍԵԼ · 1 / 5</div><div class="num" style="left:60px;top:230px;font-size:600px;color:{CR5}">3</div><h1 style="left:72px;top:880px;font-size:170px">պատճառ՝<br>գալու այսօր</h1><div class="sw" style="right:auto;left:72px">Թերթիր →</div>')
ks6 = (f'<div class="p v5" style="background:{MU};color:{TL}"><div class="a" style="left:0;top:0;width:1080px;height:640px;background:{TL}"></div><div class="tag" style="color:{CR5}">ԵԹԵ</div><h1 style="left:72px;top:210px;font-size:270px;color:{CR5};white-space:nowrap">Չգիտես</h1>'
       f'<div class="tag" style="top:704px">ԱՊԱ</div><h1 style="left:72px;top:770px;font-size:220px">Կօգնենք<br>ընտրել</h1><div class="b" style="left:72px;bottom:72px">Գրիր մեզ ցանկացած ժամի</div></div>')
SET5 = [kp1, kp2, kp3, kp4, kp5,   kp6, kp7, p5[0], p5[1], ch_cover,   ch_del, p5[5], p5[4], ch_new, ks1,   ks2, ks3, ks4, ks5, ks6]
for dd in (V + 'pk-characters/set', V + 'pk-characters/mix'):
    os.makedirs(dd, exist_ok=True)
    for n in ['barista', 'florist', 'gift', 'waiter', 'hairdresser', 'courier', 'reception']:
        Image.open(f'{L}illustrations/hf-d/png/{n}.png').resize((900, 900), Image.LANCZOS).save(f'{dd}/{n}.png')
photos(V + 'pk-characters/set', ['p09', 'p12', 'p13', 'p16', 'p18', 'p23']); photos(V + 'pk-characters/mix', ['p16', 'p18', 'p23'])
page('pk-characters/set', ['artsakh'], c5p, SET5, dict(name='Կերպարներով · 20 կաղապար', kinds=['photo'] * 7 + ['illustration'] * 7 + ['simple'] * 6), cols=5, zoom=1, pat=("'artsakh'", [15]))
page('pk-characters/mix', ['artsakh'], c5p, [kp1, p5[0], ks1, ks5, kp3, ch_del, p5[4], ks3, kp5], dict(name='Կերպարներով · խառը ցանց'), cols=3, zoom=1)
print('all packages built')
