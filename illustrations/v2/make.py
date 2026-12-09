# Illustration pack A, version 2. Original drawings: smooth rounded hands with real fingers, thinner monoline,
# one loose flat accent, tiny faces. Three base hands (grip, point, open) + props, so new themes are new props.
import math, os
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'set'); SW = 7
def L(d, ink, fill='none', w=SW): return f'<path d="{d}" fill="{fill}" stroke="{ink}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def F(d, c): return f'<path d="{d}" fill="{c}"/>'
def rpoly(pts, r):
    n = len(pts); d = ''
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]; rr = r[i] if isinstance(r, list) else r
        def to(a, b):
            l = math.hypot(b[0] - a[0], b[1] - a[1]); k = min(rr, l / 2) / l; return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        a, b = to(p1, p0), to(p1, p2)
        d += f'{"M" if i == 0 else "L"}{a[0]:.1f} {a[1]:.1f}Q{p1[0]:.1f} {p1[1]:.1f} {b[0]:.1f} {b[1]:.1f}'
    return d + 'Z'
def rr(x, y, w, h, r): return rpoly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], r)
def ell(x, y, rx, ry, bg, ink, rot=0): return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{bg}" stroke="{ink}" stroke-width="{SW}" transform="rotate({rot} {x} {y})"/>'
def fing(x, top, base, w, bg, ink): return L(f'M{x-w/2} {base}V{top+w/2}A{w/2} {w/2} 0 0 1 {x+w/2} {top+w/2}V{base}', ink, bg)
def face(x, y, ink, mood='smile'):
    o = f'<circle cx="{x-11}" cy="{y}" r="4" fill="{ink}"/><circle cx="{x+11}" cy="{y}" r="4" fill="{ink}"/>'
    if mood == 'smile': o += L(f'M{x-10} {y+13}Q{x} {y+25} {x+10} {y+13}', ink, 'none', 6)
    if mood == 'open': o += L(f'M{x-9} {y+13}H{x+9}Q{x+9} {y+30} {x} {y+30}Q{x-9} {y+30} {x-9} {y+13}Z', ink, 'none', 6)
    if mood == 'oh': o += f'<ellipse cx="{x}" cy="{y+19}" rx="5" ry="7" fill="none" stroke="{ink}" stroke-width="6"/>'
    if mood == 'wink': o = f'<circle cx="{x-11}" cy="{y}" r="4" fill="{ink}"/>' + L(f'M{x+5} {y}Q{x+11} {y-7} {x+17} {y}', ink, 'none', 6) + L(f'M{x-10} {y+13}Q{x} {y+25} {x+10} {y+13}', ink, 'none', 6)
    return o
def sparks(x, y, c, n, r0, r1, a0, a1):
    o = ''
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / max(1, n - 1)); o += f'<line x1="{x+r0*math.cos(a):.1f}" y1="{y+r0*math.sin(a):.1f}" x2="{x+r1*math.cos(a):.1f}" y2="{y+r1*math.sin(a):.1f}" stroke="{c}" stroke-width="7" stroke-linecap="round"/>'
    return o
def at(inner, x, y, rot=0, s=1): return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{inner}</g>'
def palm(bg, ink, w=150, h=170, r=44): return L(rpoly([(-w/2 + 12, -h/2), (w/2 - 4, -h/2 + 8), (w/2, h/2 - 4), (-w/2, h/2)], [r, r - 6, r + 8, r + 2]), ink, bg)
def knuck(x, y, n, bg, ink, rx=23, ry=18, step=29, rot=-8, horiz=False):
    return ''.join(ell(x + (i * step if horiz else 0), y + (0 if horiz else i * step), ry if horiz else rx, rx if horiz else ry, bg, ink, rot) for i in range(n))
def grip(bg, ink, obj, kx, mood='smile', fx=-22, fy=14, ky=-46):   # palm behind, object in front, fingers wrap its far edge
    return palm(bg, ink) + face(fx, fy, ink, mood) + obj + knuck(kx, ky, 4, bg, ink)
def point(bg, ink, mood='smile'):
    return ell(-72, 4, 17, 34, bg, ink, -30) + ell(-2, -78, 18, 24, bg, ink, 2) + ell(28, -74, 18, 24, bg, ink, 8) + ell(56, -64, 17, 23, bg, ink, 14) + palm(bg, ink, 140, 160) + fing(-44, -170, -40, 38, bg, ink) + face(4, 22, ink, mood)
def openh(bg, ink, mood='open'):
    o = ell(-82, 6, 17, 38, bg, ink, -34) + L(rpoly([(-70, -50), (70, -50), (72, 100), (-66, 100)], [20, 20, 52, 48]), ink, bg)
    for x, t in ((-48, -150), (-16, -172), (16, -166), (48, -140)): o += fing(x, t, -24, 32, bg, ink)
    return o + face(0, 40, ink, mood)
def fist(bg, ink, mood='smile'):   # seen from the front, four knuckles across
    return palm(bg, ink, 170, 140, 46) + knuck(-44, -52, 4, bg, ink, 22, 20, 30, 0, True) + face(4, 16, ink, mood)
def svg(bg, inner): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400"><rect width="400" height="400" fill="{bg}"/>{inner}</svg>'
PAL = {'mint': ('#A9DCD9', '#111111', '#FF5A3C'), 'cream-coral': ('#F8F0E8', '#33235C', '#FF5C6C'), 'cream-teal': ('#F8F0E8', '#33235C', '#5EDCC4'), 'cream-sun': ('#F8F0E8', '#33235C', '#FFC86B'),
       'lime': ('#FFF9F2', '#0E4A4F', '#D4FF4F'), 'lilac': ('#F8F0E8', '#2A1D52', '#C6B6F7'), 'pink': ('#FFA3AF', '#4A1230', '#EEEBD6'), 'blue': ('#FFF9F2', '#33235C', '#3B9AD9')}
def coffee(p):
    bg, ink, ac = PAL[p]; cup = F(rr(44, -34, 92, 52, 6), ac) + L('M40 -92H132L122 84Q121 94 111 94H61Q51 94 50 84Z', ink) + L(rr(30, -116, 112, 24, 10), ink, bg)
    steam = L('M176 70q-14 -16 0 -32t0 -32M204 78q-14 -16 0 -32', ac, 'none', 7)
    return svg(bg, steam + at(grip(bg, ink, cup, 124, 'oh'), 170, 232, -6))
def phone(p):
    bg, ink, ac = PAL[p]; ph = L(rr(30, -128, 108, 214, 22), ink, bg) + F(rr(46, -110, 80, 176, 10), ac) + L('M62 -70H104M62 -46H92', ink, 'none', 6)
    return svg(bg, at(grip(bg, ink, ph, 136, 'smile', -26, 30, -40), 160, 236, 8) + sparks(292, 92, ac, 4, 18, 36, -80, 10))
def discount(p):
    bg, ink, ac = PAL[p]; o = f'<circle cx="262" cy="110" r="64" fill="{ac}"/>' + L('M240 134L286 86', ink, 'none', 7) + f'<circle cx="243" cy="92" r="10" fill="none" stroke="{ink}" stroke-width="7"/><circle cx="283" cy="128" r="10" fill="none" stroke="{ink}" stroke-width="7"/>'
    return svg(bg, o + sparks(262, 110, ac, 4, 78, 94, -70, 20) + at(point(bg, ink, 'open'), 178, 284, 22))
def calendar(p):
    bg, ink, ac = PAL[p]; o = F(rr(196, 62, 150, 140, 22), ac) + L(rr(186, 50, 150, 140, 18), ink) + L('M186 88H336M224 38V62M298 38V62', ink) + L('M232 138L254 160L294 116', ink, 'none', 8)
    return svg(bg, o + at(point(bg, ink, 'smile'), 150, 292, 26))
def bag(p):
    bg, ink, ac = PAL[p]; o = F(rr(124, 222, 180, 150, 14), ac) + L(rr(110, 210, 180, 150, 12), ink, bg) + L('M164 210V176M236 210V176', ink) + L('M150 250H250', ink, 'none', 6)
    return svg(bg, o + at(fist(bg, ink, 'wink'), 200, 128, -4, .9) + sparks(326, 196, ac, 3, 0, 20, -60, 20))
def megaphone(p):
    bg, ink, ac = PAL[p]; o = F('M150 128L312 62V214L150 170Z', ac) + L('M140 122L300 56V208L140 164Z', ink) + L(rr(104, 120, 40, 48, 12), ink, bg) + L('M190 172V214', ink) + L('M332 96L356 82M338 132H368M332 168L356 182', ac, 'none', 8)
    return svg(bg, o + at(fist(bg, ink, 'open'), 186, 292, 5, .95))
def star(p):
    bg, ink, ac = PAL[p]; pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36); r = 50 if i % 2 == 0 else 24; pts.append((200 + r * math.cos(a), 78 + r * math.sin(a)))
    return svg(bg, F(rpoly(pts, 8), ac) + sparks(200, 78, ac, 5, 64, 82, -160, -20) + at(openh(bg, ink, 'open'), 204, 280, 0, .95))
def hello(p):
    bg, ink, ac = PAL[p]; o = F(rr(214, 46, 150, 92, 30), ac) + F('M244 130L232 164L276 134Z', ac) + L('M244 94q11 -16 22 0t22 0t22 0', ink, 'none', 7)
    return svg(bg, o + at(openh(bg, ink, 'smile'), 160, 276, -14, .95) + L('M40 150q-12 18 -4 38M62 132q-8 10 -8 22', ac, 'none', 7))
SET = [('coffee', coffee, 'pink'), ('phone', phone, 'lilac'), ('discount', discount, 'cream-sun'), ('calendar', calendar, 'cream-teal'), ('bag', bag, 'lime'), ('announce', megaphone, 'mint'), ('review', star, 'cream-coral'), ('hello', hello, 'blue')]
for n, fn, p in SET: open(os.path.join(OUT, n + '.svg'), 'w').write(fn(p))
html = '<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#222}div{display:grid;grid-template-columns:repeat(4,480px)}img{width:480px;height:480px;display:block}</style><div>' + ''.join(f'<img src="/@film/set/{n}.svg">' for n, _, _ in SET) + '</div><script>window.DUR=1;window.render=()=>{};Promise.all([...document.images].map(i=>i.decode().catch(()=>{}))).then(()=>{window.READY=true})</script>'
open(os.path.join(HERE, 'index.html'), 'w').write(html); print(len(SET))
