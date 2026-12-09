# Kwisty Fashion School: the 9-post example ("Editorial" package, brand colours) shown as an Instagram profile page, to present to the client (owner, 2026-11-29).
# A mockup, not a screenshot: name, bio lines, highlight names and the three counts are copied from the public profile as seen on 2026-11-29;
# the phone number is left out; the avatar is the round KW mark from kwisty.am (80 px, enlarged); highlight covers and post photos are from kwisty.am.
import os, sys
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, A + 'guide')
from feed_mockup import CSS, BACK, GRID, REEL, TAG, NAV, icon
K = os.environ.get('KDIR', 'nurb'); O = A + 'brands/kwisty/' + K + '/'; out = O + 'insta/'; os.makedirs(out, exist_ok=True)
from PIL import Image; Image.open(A + 'photos/kwisty/src/image_2_1.png').convert('RGBA').resize((240, 240), Image.LANCZOS).save(out + 'mark.png')
posts = sorted(f for f in os.listdir(O + 'posts') if f.endswith('.jpg'))
HL = [('Fashion Show', 'lookb1-i', '50% 30%'), ('About Us', 'about1-i', '50% 30%'), ('Stylistics', 'image3', '50% 15%'), ('Design', 'atelier2-i', '50% 50%'), ('Modeling', 'image1', '50% 30%')]
if K != 'nurb': HL = [('Fashion Show', 'image2_1', '50% 20%'), ('About Us', 'about1', '50% 30%'), ('Stylistics', 'image3', '50% 10%'), ('Design', 'image4_1', '50% 20%'), ('Modeling', 'image1', '50% 30%')]
HSRC = (lambda p: f'../x/set/{p}.jpg') if K == 'nurb' else (lambda p: f'file://{A}photos/kwisty/{p}.jpg')
DOTS = icon('<circle cx="5" cy="12" r="1.3" fill="#111"/><circle cx="12" cy="12" r="1.3" fill="#111"/><circle cx="19" cy="12" r="1.3" fill="#111"/>')
EXTRA = ('.bar2{display:flex;align-items:center;gap:26px;padding:30px 40px 22px}.bar2 b{font-size:46px;font-weight:700;flex:1}'
 '.av.t{background:#771021;color:#FAF8F6;font-family:Noto Serif Display,serif;font-stretch:62.5%;text-align:center;line-height:1;border-color:#771021}.av.t b{display:block;font-size:92px;font-weight:400;letter-spacing:.04em}.av.t span{font-size:27px;letter-spacing:.14em}.hd{display:flex;align-items:center;padding:14px 44px 0}.av{width:232px;height:232px;border-radius:50%;border:3px solid #dbdbdb;display:grid;place-items:center;background:#fff;flex:none}.av img{width:196px}'
 '.st{flex:1;display:flex;justify-content:space-around;text-align:center;padding-left:30px}.st b{display:block;font-size:46px;font-weight:700}.st span{font-size:36px}'
 '.bio{padding:26px 44px 0;font-size:37px;line-height:1.38}.bio b{font-weight:700;display:block}.bio .c{color:#737373}.bio .l{color:#00376b;font-weight:600}'
 '.bt{display:flex;gap:16px;padding:34px 44px 0}.bt div{flex:1;text-align:center;font-size:37px;font-weight:700;padding:20px 0 24px;border-radius:22px;background:#efefef}.bt div:first-child{background:#0095f6;color:#fff}'
 '.hl{display:flex;gap:34px;padding:44px 44px 34px}.hl div{width:186px;text-align:center;font-size:30px;white-space:nowrap}.hl i{display:block;width:170px;height:170px;border-radius:50%;margin:0 auto 14px;border:3px solid #dbdbdb;padding:8px;box-sizing:border-box}.hl img{width:100%;height:100%;border-radius:50%;object-fit:cover;display:block}')
html = ('<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@400;600;700&family=Noto+Serif+Display:wdth,wght@62.5,500&display=swap"><style>' + CSS + EXTRA + '</style>'
 '<div class="ph"><div class="top"><span>10:53</span><span style="font-size:30px;letter-spacing:.2em">●●●</span></div>'
 '<div class="bar2">' + BACK + '<b>kwisty_school</b>' + DOTS + '</div>'
 '<div class="hd"><div class="av" style="border-color:#771021;background:#771021"><img src="mark.png" style="width:232px;border-radius:50%"></div><div class="st"><div><b>185</b><span>հրապարակում</span></div><div><b>8 661</b><span>հետևորդ</span></div><div><b>10</b><span>հետևում է</span></div></div></div>'
 '<div class="bio"><b>Kwisty Fashion School | Where Style Meets Excellence | Since 2012</b><span class="c">Education</span><br>▫️ KWISTY Fashion School<br>▫️ modeling • photomodeling • design • stylistics<br>▫️ Be iconic. Ages 3–26<br>📍 Yerevan | Worldwide Style<br><span class="l">www.kwisty.am</span></div>'
 '<div class="bt"><div>Հետևել</div><div>Գրել</div></div>'
 '<div class="hl">' + ''.join(f'<div><i><img src="{HSRC(p)}" style="object-position:{pos}"></i>{n}</div>' for n, p, pos in HL) + '</div>'
 '<div class="tabs"><div>' + GRID + '</div><div>' + REEL + '</div><div>' + TAG + '</div></div><div class="g">' + ''.join(f'<img src="../posts/{f}">' for f in posts) + '</div><div class="nav">' + NAV + '</div><div class="home"></div></div>')
open(out + 'index.html', 'w').write(html); print('ok', len(posts))
