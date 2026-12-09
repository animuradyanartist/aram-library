# Illustration pack A, test: friendly hand-characters holding things. Original drawings in a monoline style:
# one thick rounded outline, one flat accent shape that sits loosely behind the line, tiny faces, a few spark dashes.
# Every picture is built from the same parts, so new themes are new props, not new drawing styles.
import math, os
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'set-a'); SW = 9
def smooth(pts, closed=True, t=0.5):
    n = len(pts); d = f'M{pts[0][0]:.1f} {pts[0][1]:.1f}'
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if closed or i > 0 else pts[i]; p1 = pts[i]; p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed or i + 2 < n else p2
        c1 = (p1[0] + (p2[0] - p0[0]) * t / 3 * 2, p1[1] + (p2[1] - p0[1]) * t / 3 * 2)
        c2 = (p2[0] - (p3[0] - p1[0]) * t / 3 * 2, p2[1] - (p3[1] - p1[1]) * t / 3 * 2)
        d += f' C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}'
    return d + (' Z' if closed else '')
def line(d, ink, w=SW, fill='none'): return f'<path d="{d}" fill="{fill}" stroke="{ink}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def flat(d, c): return f'<path d="{d}" fill="{c}"/>'
def rrect(x, y, w, h, r): return f'M{x+r} {y}H{x+w-r}Q{x+w} {y} {x+w} {y+r}V{y+h-r}Q{x+w} {y+h} {x+w-r} {y+h}H{x+r}Q{x} {y+h} {x} {y+h-r}V{y+r}Q{x} {y} {x+r} {y}Z'
def dot(x, y, ink, r=5.2): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{ink}"/>'
def face(x, y, ink, mood='smile', s=1.0):
    o = dot(x - 13 * s, y, ink, 5 * s) + dot(x + 13 * s, y, ink, 5 * s)
    if mood == 'smile': o += line(f'M{x-12*s} {y+17*s}Q{x} {y+30*s} {x+12*s} {y+17*s}', ink, 7)
    elif mood == 'open': o += line(f'M{x-11*s} {y+16*s}H{x+11*s}Q{x+11*s} {y+36*s} {x} {y+36*s}Q{x-11*s} {y+36*s} {x-11*s} {y+16*s}Z', ink, 7)
    elif mood == 'oh': o += f'<ellipse cx="{x}" cy="{y+24*s}" rx="{6*s}" ry="{8*s}" fill="none" stroke="{ink}" stroke-width="7"/>'
    elif mood == 'flat': o += line(f'M{x-9*s} {y+20*s}L{x+9*s} {y+17*s}', ink, 7)
    return o
def sparks(x, y, c, n=5, r0=34, r1=52, a0=-150, a1=-30, w=8):
    o = ''
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (n - 1)); o += f'<line x1="{x+r0*math.cos(a):.1f}" y1="{y+r0*math.sin(a):.1f}" x2="{x+r1*math.cos(a):.1f}" y2="{y+r1*math.sin(a):.1f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
    return o
def body(cx, cy, w, h, bg, ink, lean=0):
    # a soft, slightly lopsided palm
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    pts = [(x0 + w * .16 + lean, y0 + h * .03), (cx + lean * .6, y0 - h * .02), (x1 - w * .14 + lean * .3, y0 + h * .05), (x1 + w * .02, y0 + h * .3), (x1 + w * .01, cy + h * .12),
           (x1 - w * .08, y1 - h * .12), (cx + w * .1, y1 + h * .02), (x0 + w * .2, y1 - h * .01), (x0 - w * .01, y1 - h * .22), (x0 - w * .03, cy - h * .05), (x0 + w * .02 + lean, y0 + h * .2)]
    return line(smooth(pts), ink, SW, bg)
def knuckles(x, y, n, step, rx, ry, bg, ink, rot=0, vertical=True):
    o = ''
    for i in range(n):
        cx, cy = (x, y + i * step) if vertical else (x + i * step, y)
        o += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{bg}" stroke="{ink}" stroke-width="{SW}" transform="rotate({rot} {cx} {cy})"/>'
    return o
def finger(x, y, w, h, bg, ink, rot=0):
    return f'<g transform="rotate({rot} {x} {y+h})">' + line(f'M{x-w/2} {y+h}V{y+w/2}Q{x-w/2} {y} {x} {y}Q{x+w/2} {y} {x+w/2} {y+w/2}V{y+h}', ink, SW, bg) + '</g>'
def svg(bg, inner): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400"><rect width="400" height="400" fill="{bg}"/>{inner}</svg>'

PAL = {'mint': ('#A9DCD9', '#111111', '#FF5A3C'), 'lime': ('#FFF9F2', '#0E4A4F', '#D4FF4F'), 'lilac': ('#F8F0E8', '#2A1D52', '#C6B6F7'),
       'pink': ('#FFA3AF', '#4A1230', '#EEEBD6'), 'blue': ('#FFF9F2', '#33235C', '#3B9AD9'), 'coral': ('#F8F0E8', '#33235C', '#FF5C6C'), 'sun': ('#F8F0E8', '#33235C', '#FFC86B'), 'teal': ('#F8F0E8', '#33235C', '#5EDCC4')}
A = {}
def cup(p):
    bg, ink, ac = PAL[p]; o = flat(rrect(122, 178, 118, 60, 6), ac)
    o += line('M118 120H244L232 300Q231 312 219 312H143Q131 312 130 300Z', ink) + line(rrect(108, 96, 146, 26, 10), ink, SW, bg) + line(rrect(128, 76, 106, 22, 9), ink, SW, bg)
    o += body(262, 236, 150, 170, bg, ink) + knuckles(196, 176, 4, 38, 30, 20, bg, ink, -6) + face(286, 214, ink, 'oh')
    return svg(bg, o)
def phone(p):
    bg, ink, ac = PAL[p]; o = body(160, 250, 170, 190, bg, ink, -8) + face(120, 270, ink, 'smile', .9)
    o += line(rrect(176, 78, 128, 236, 26), ink, SW, bg) + flat(rrect(190, 94, 100, 204, 14), ac)
    o += knuckles(304, 170, 4, 36, 20, 17, bg, ink, 10) + sparks(150, 110, ac, 4, 20, 40, -160, -70)
    return svg(bg, o)
def heart(p):
    bg, ink, ac = PAL[p]; hx, hy = 200, 104
    o = flat(f'M{hx} {hy+44}C{hx-70} {hy-6} {hx-34} {hy-52} {hx} {hy-18}C{hx+34} {hy-52} {hx+70} {hy-6} {hx} {hy+44}Z', ac) + sparks(hx, hy - 4, ac, 6, 58, 78, -165, -15)
    o += finger(176, 150, 46, 110, bg, ink, -7) + finger(226, 150, 46, 110, bg, ink, 9) + body(200, 290, 180, 150, bg, ink) + face(200, 286, ink, 'smile')
    return svg(bg, o)
def gift(p):
    bg, ink, ac = PAL[p]; o = flat(rrect(110, 92, 180, 110, 12), ac)
    o += line('M112 124L288 170M112 170L288 124', ink, 8) + line('M200 147C176 118 168 142 200 147C232 118 224 142 200 147M192 150L184 176M208 150L216 176', ink, 7)
    o += body(200, 280, 230, 130, bg, ink, 10) + knuckles(126, 214, 4, 44, 26, 22, bg, ink, 0, False) + face(250, 276, ink, 'open')
    return svg(bg, o)
def envelope(p):
    bg, ink, ac = PAL[p]; o = flat(rrect(156, 76, 190, 132, 26), ac) + line('M182 108L250 166L318 108', ink, 8)
    o += body(170, 276, 180, 170, bg, ink, 12) + finger(214, 150, 44, 96, bg, ink, 22) + knuckles(250, 232, 3, 36, 22, 18, bg, ink, 12) + face(138, 290, ink, 'open', .9)
    return svg(bg, o)
def tag(p):
    bg, ink, ac = PAL[p]; o = f'<circle cx="262" cy="124" r="70" fill="{ac}"/>' + line('M236 150L288 98', ink, 8) + f'<circle cx="240" cy="104" r="11" fill="none" stroke="{ink}" stroke-width="8"/><circle cx="284" cy="144" r="11" fill="none" stroke="{ink}" stroke-width="8"/>'
    o += body(170, 270, 190, 170, bg, ink, -6) + finger(214, 150, 46, 92, bg, ink, 24) + face(150, 262, ink, 'smile') + sparks(262, 124, ac, 4, 84, 100, -60, 30)
    return svg(bg, o)
def pencil(p):
    bg, ink, ac = PAL[p]; o = line(smooth([(70, 250), (84, 300), (112, 296), (116, 250), (140, 240), (150, 262)], False), ac, 9)
    o += body(250, 264, 170, 190, bg, ink) + face(240, 300, ink, 'open')
    o += '<g transform="rotate(38 220 190)">' + line(rrect(96, 172, 230, 36, 6), ink, SW, bg) + flat('M326 172H352Q360 172 360 180V200Q360 208 352 208H326Z', ac) + line('M96 172L62 190L96 208Z', ink, SW, bg) + line('M130 172V208M300 172V208', ink, 7) + '</g>'
    o += knuckles(238, 178, 2, 0, 34, 26, bg, ink, 30)
    return svg(bg, o)
def megaphone(p):
    bg, ink, ac = PAL[p]; o = flat('M150 150L300 84V236L150 190Z', ac) + line('M150 150L300 84V236L150 190Z', ink) + line(rrect(112, 146, 44, 48, 12), ink, SW, bg)
    o += line('M326 124L352 108M332 160H362M326 196L352 212', ac, 9)
    o += body(160, 290, 180, 150, bg, ink) + knuckles(108, 222, 4, 36, 22, 20, bg, ink, 0, False) + face(196, 296, ink, 'open')
    return svg(bg, o)
SET = [('coffee', cup, 'pink'), ('phone', phone, 'lilac'), ('heart', heart, 'coral'), ('gift', gift, 'lime'), ('message', envelope, 'mint'), ('discount', tag, 'sun'), ('write', pencil, 'blue'), ('announce', megaphone, 'teal')]
for name, fn, pal in SET:
    open(os.path.join(OUT, f'{name}.svg'), 'w').write(fn(pal))
html = '<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#222}div{display:grid;grid-template-columns:repeat(4,480px)}img{width:480px;height:480px;display:block}</style><div>' + ''.join(f'<img src="/@film/set-a/{n}.svg">' for n, _, _ in SET) + '</div><script>window.DUR=1;window.render=()=>{};Promise.all([...document.images].map(i=>i.decode().catch(()=>{}))).then(()=>{window.READY=true})</script>'
open(os.path.join(HERE, 'index.html'), 'w').write(html); print(len(SET), 'drawings')
