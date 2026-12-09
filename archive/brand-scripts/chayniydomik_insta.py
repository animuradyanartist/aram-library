# Tea Lodge (chayniydomik): the 9-post example (Earthy, brand colours, the cafe's own photos) shown as an Instagram profile page, to present to the client (owner, 2026-11-29).
# A mockup, not a screenshot: name, bio lines, highlight names and the three counts are copied from the public profile as seen on 2026-11-29;
# the phone number is left out; the avatar is the badge cut from a screen capture of the profile picture; highlight covers are the cafe's own photos.
import os, sys
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, A + 'guide')
from feed_mockup import CSS, BACK, GRID, REEL, TAG, NAV, icon
O = A + 'brands/chayniydomik/earthy/'; out = O + 'insta/'; os.makedirs(out, exist_ok=True)
posts = sorted(f for f in os.listdir(O + 'posts') if f.endswith('.jpg'))
HL = [('Tea Lodge', 'DJbNdgvIATg', '50% 40%'), ('Breakfast', 'DcDfNy8CPdA', '50% 75%'), ('Desserts', 'DaCj73hIUPX', '50% 50%'), ('MENU', 'DLu2w0zor0C', '50% 50%'), ('ՄԵՆՅՈՒ', 'DP_-C_ZiMCE', '60% 50%')]
DOTS = icon('<circle cx="5" cy="12" r="1.3" fill="#111"/><circle cx="12" cy="12" r="1.3" fill="#111"/><circle cx="19" cy="12" r="1.3" fill="#111"/>')
EXTRA = ('.bar2{display:flex;align-items:center;gap:26px;padding:30px 40px 22px}.bar2 b{font-size:46px;font-weight:700;flex:1}'
 '@font-face{font-family:olive;src:url(../x/set/olive.ttf)}.av.t{background:#1F5F99;color:#FFFDF8;font-family:olive;text-align:center;line-height:1;border-color:#1F5F99}.av.t b{display:block;font-size:58px;font-weight:400;letter-spacing:.04em}.av.t span{font-size:58px;letter-spacing:.14em}.hd{display:flex;align-items:center;padding:14px 44px 0}.av{width:232px;height:232px;border-radius:50%;border:3px solid #dbdbdb;display:grid;place-items:center;background:#fff;flex:none}.av img{width:196px}'
 '.st{flex:1;display:flex;justify-content:space-around;text-align:center;padding-left:30px}.st b{display:block;font-size:46px;font-weight:700}.st span{font-size:36px}'
 '.bio{padding:26px 44px 0;font-size:37px;line-height:1.38}.bio b{font-weight:700;display:block}.bio .c{color:#737373}.bio .l{color:#00376b;font-weight:600}'
 '.bt{display:flex;gap:16px;padding:34px 44px 0}.bt div{flex:1;text-align:center;font-size:37px;font-weight:700;padding:20px 0 24px;border-radius:22px;background:#efefef}.bt div:first-child{background:#0095f6;color:#fff}'
 '.hl{display:flex;gap:34px;padding:44px 44px 34px}.hl div{width:186px;text-align:center;font-size:30px;white-space:nowrap}.hl i{display:block;width:170px;height:170px;border-radius:50%;margin:0 auto 14px;border:3px solid #dbdbdb;padding:8px;box-sizing:border-box}.hl img{width:100%;height:100%;border-radius:50%;object-fit:cover;display:block}')
html = ('<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@400;600;700&display=swap"><style>' + CSS + EXTRA + '</style>'
 '<div class="ph"><div class="top"><span>10:53</span><span style="font-size:30px;letter-spacing:.2em">●●●</span></div>'
 '<div class="bar2">' + BACK + '<b>chayniydomik</b>' + DOTS + '</div>'
 '<div class="hd"><div class="av"><img src="../x/set/logo.png" style="width:226px"></div><div class="st"><div><b>300</b><span>հրապարակում</span></div><div><b>6 554</b><span>հետևորդ</span></div><div><b>2</b><span>հետևում է</span></div></div></div>'
 '<div class="bio"><b>Чайный Домик (Tea Lodge)</b><span class="c">Cafe</span><br>Continuing traditions...<br>Open hours<br>9:30-00:00<br>10:00-00:00 (weekend)<br><span class="c">Beyrut street, Yerevan, Armenia</span></div>'
 '<div class="bt"><div>Հետևել</div><div>Գրել</div></div>'
 '<div class="hl">' + ''.join(f'<div><i><img src="file://{A}photos/chayniydomik/src/{p}.jpg" style="object-position:{pos}"></i>{n}</div>' for n, p, pos in HL) + '</div>'
 '<div class="tabs"><div>' + GRID + '</div><div>' + REEL + '</div><div>' + TAG + '</div></div><div class="g">' + ''.join(f'<img src="../posts/{f}">' for f in posts) + '</div><div class="nav">' + NAV + '</div><div class="home"></div></div>')
open(out + 'index.html', 'w').write(html); print('ok', len(posts))
