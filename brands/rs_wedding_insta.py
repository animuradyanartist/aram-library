# RS Wedding Design: the 9-post example shown as an Instagram profile page, to present to the client (owner, 2026-11-29).
# A mockup, not a screenshot: name, bio lines, highlight names and the three counts are copied from the public profile as seen on 2026-11-29;
# phone numbers are left out; highlight covers and post photos are Unsplash stock, not the brand's own.
import os, sys
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, A + 'guide')
from feed_mockup import CSS, BACK, GRID, REEL, TAG, NAV, icon
O = A + 'brands/rs-wedding/' + (os.environ['RSDIR'] + '/' if os.environ.get('RSDIR') else 'g' + os.environ['GROUP'] + '/' if os.environ.get('GROUP') else ''); out = O + 'insta/'; os.makedirs(out, exist_ok=True)
posts = sorted(f for f in os.listdir(O + 'posts') if f.endswith('.jpg'))
HL = [('Ընթացքը', 'w2', '50% 40%'), ('Идея', 'w5', '50% 45%'), ('Ֆոտոզոնա', 'w1', '50% 35%'), ('Ֆուրշետ', 'w3', '30% 40%'), ('Հարսի սենյակ', 'w6', '50% 50%')]
DOTS = icon('<circle cx="5" cy="12" r="1.3" fill="#111"/><circle cx="12" cy="12" r="1.3" fill="#111"/><circle cx="19" cy="12" r="1.3" fill="#111"/>')
EXTRA = ('.bar2{display:flex;align-items:center;gap:26px;padding:30px 40px 22px}.bar2 b{font-size:46px;font-weight:700;flex:1}'
 '.hd{display:flex;align-items:center;padding:14px 44px 0}.av{width:232px;height:232px;border-radius:50%;border:3px solid #dbdbdb;display:grid;place-items:center;background:#fff;flex:none}.av img{width:196px}'
 '.st{flex:1;display:flex;justify-content:space-around;text-align:center;padding-left:30px}.st b{display:block;font-size:46px;font-weight:700}.st span{font-size:36px}'
 '.bio{padding:26px 44px 0;font-size:37px;line-height:1.38}.bio b{font-weight:700;display:block}.bio .c{color:#737373}.bio .l{color:#00376b;font-weight:600}'
 '.bt{display:flex;gap:16px;padding:34px 44px 0}.bt div{flex:1;text-align:center;font-size:37px;font-weight:700;padding:20px 0 24px;border-radius:22px;background:#efefef}.bt div:first-child{background:#0095f6;color:#fff}'
 '.hl{display:flex;gap:34px;padding:44px 44px 34px}.hl div{width:186px;text-align:center;font-size:30px;white-space:nowrap}.hl i{display:block;width:170px;height:170px;border-radius:50%;margin:0 auto 14px;border:3px solid #dbdbdb;padding:8px;box-sizing:border-box}.hl img{width:100%;height:100%;border-radius:50%;object-fit:cover;display:block}')
html = ('<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@400;600;700&display=swap"><style>' + CSS + EXTRA + '</style>'
 '<div class="ph"><div class="top"><span>10:53</span><span style="font-size:30px;letter-spacing:.2em">●●●</span></div>'
 '<div class="bar2">' + BACK + '<b>rs_wedding_design</b>' + DOTS + '</div>'
 '<div class="hd"><div class="av"><img src="../x/set/logo-dark.png"></div><div class="st"><div><b>2 076</b><span>հրապարակում</span></div><div><b>3 631</b><span>հետևորդ</span></div><div><b>6 359</b><span>հետևում է</span></div></div></div>'
 '<div class="bio"><b>wedding design by Ruzanna and Svetlana</b><span class="c">Blogger</span><br>From weddings to birthdays and everything in between<br>▫️ Ֆուրշետներ<br>▫️ Դեկորներ<br>▫️ Հարսանեկան պարագաներ<br><span class="l">facebook.com/rsfurshet</span></div>'
 '<div class="bt"><div>Հետևել</div><div>Գրել</div></div>'
 '<div class="hl">' + ''.join(f'<div><i><img src="file://{A}photos/rs-wedding/{p}.jpg" style="object-position:{pos}"></i>{n}</div>' for n, p, pos in HL) + '</div>'
 '<div class="tabs"><div>' + GRID + '</div><div>' + REEL + '</div><div>' + TAG + '</div></div><div class="g">' + ''.join(f'<img src="../posts/{f}">' for f in posts) + '</div><div class="nav">' + NAV + '</div><div class="home"></div></div>')
open(out + 'index.html', 'w').write(html); print('ok', len(posts))
