# Real-brand trial 1: Fluentra (instagram.com/fluen_tra). Colours as visible on the profile: blue avatar, coral dot, ink highlight.
# Package chosen by the guide: no brand photos -> illustration pack; fully recolourable -> Clean line. Posts are in English, like the page.
import os, sys, runpy, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand_colours import roles
V = '/Users/animuradyan/project/Zarg-video/aram-library/variants/'
ns = runpy.run_path(V + 'build.py'); a, page, c2 = ns['a'], ns['page'], ns['c2']
R = roles('#4E7CFF', '#FF7A5C', '#101828'); D, Li, So, St, Br, Po = (R[k] for k in ('dark', 'light', 'soft', 'strong', 'bright', 'pop'))
json.dump({k: v for k, v in R.items()}, open(os.path.dirname(os.path.abspath(__file__)) + '/demo/fluentra-roles.json', 'w'), indent=1)
def P(bg, fg, inner): return f'<div class="p v2" style="background:{bg};color:{fg}">{inner}</div>'
T = lambda t: f'<div class="tag">{t}</div>'
posts = [
 P(So, D, T('THE COURSE') + a('book', 250, 110, 580, ink=D, acc=St) + '<h1 style="left:72px;bottom:150px;font-size:180px">A real course,<br>A1 to C1</h1><div class="b" style="left:72px;bottom:72px">24 lessons in every level</div>'),
 P(Li, D, f'<h1 style="left:72px;top:250px;font-size:190px">Learning<br>English<br><span style="color:{St}">shouldn&#39;t<br>be boring</span></h1>' + a('party', 640, 900, 380, ink=D, acc=Br)),
 P(St, Li, T('CAROUSEL · 1 / 5') + '<h1 style="left:72px;top:230px;font-size:220px">3 idioms<br>you&#39;ll use<br>this week</h1>' + a('phone-chat', 560, 820, 470, ink=Li, acc=D) + '<div class="sw" style="right:auto;left:72px">Swipe →</div>'),
 P(D, Li, T('FREE') + f'<div class="num" style="left:60px;top:210px;font-size:500px;color:{Br}">1–2</div><h1 style="left:72px;top:660px;font-size:150px">First two lessons<br>are free</h1>' + a('gift', 620, 860, 420, ink=Li, acc=St) + f'<div class="cta" style="left:72px;bottom:72px;background:{Br};color:{D}">Start now</div>'),
 P(Br, D, T('LEVEL TEST') + a('search', 420, 110, 580, ink=D, acc=Li) + '<h1 style="left:72px;bottom:150px;font-size:180px">Find your<br>level</h1><div class="b" style="left:72px;bottom:72px">Free test · 30 questions</div>'),
 P(So, D, a('high-five', 250, 90, 580, ink=D, acc=Br) + '<h1 style="left:72px;bottom:190px;font-size:160px">Thank you<br>for learning<br>with us</h1><div class="b" style="left:72px;bottom:72px">fluentra.pro</div>'),
 P(Li, D, T('WORDS') + f'<h1 style="left:72px;top:250px;font-size:200px">Stop saying<br>“very”<br><span style="color:{St}">6 better words</span></h1>' + a('write', 600, 880, 430, ink=D, acc=So)),
 P(St, Li, T('NEW') + a('announce', 250, 110, 580, ink=Li, acc=D) + '<h1 style="left:72px;bottom:150px;font-size:180px">Speak English<br>out loud</h1><div class="b" style="left:72px;bottom:72px">Speaking practice is here</div>'),
 P(D, Li, T('ANYWHERE') + a('laptop', 420, 110, 580, ink=Li, acc=Br) + '<h1 style="left:72px;bottom:150px;font-size:180px">On your phone<br>or computer</h1><div class="b" style="left:72px;bottom:72px">Nothing to install</div>')]
page('../guide/demo/fluentra', ['bebas'], c2, posts, dict(name='fluentra trial'), cols=3, zoom=.4)
print(json.dumps(R, indent=1))
