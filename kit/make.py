#!/usr/bin/env python3
# ARAM POST KIT: one engine for every brand and every day. Nothing is designed from zero.
#   A brand   = brands/<brand>/brand.json   (name, colours, tone, footer, where its photos / references / skill are)
#   A week    = brands/<brand>/weeks/<week>.json   (per post: template options, photo name, the words, the plan line)
#   THE RENDERER ONLY. Production posts are made by kit/aram_flow.py, which calls this with ARAM_STAGE=flow-build.
#   Run by hand (python3 kit/make.py <brand> <week>) it is a debug/trial render: the folder is marked NOT-FOR-DELIVERY.
#   It writes brands/<brand>/kit-<week>/ : index.html, posts/*.jpg + sheet.jpg, small/*.jpg (320 px wide), checks.txt, judges.md
#   and exits with 1 if an automatic check fails. A folder that already holds posts is never overwritten: pass a new week name (…-b, -c).
# Words: "*word*" = slanted, "|" = line break. Templates: "photo" (text stacked on the photo's calm zone) and "flat" (brand colour, optional inset).
import glob, json, os, sys, subprocess, shutil, re, html as html_lib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
NODE_CWD = L if os.path.isdir(L + 'node_modules/playwright-core') else os.path.expanduser('~/lemo-opuscar')   # `npm run setup` in the repo root installs the renderer here

def small(src, dst):  # the phone copy: 320 px WIDE (the one convention, kit/quality.py)
    try:
        from PIL import Image
        im = Image.open(src).convert('RGB'); im.resize((320, round(320 * im.height / im.width)), Image.LANCZOS).save(dst, quality=90)
    except ImportError: print('NO SMALL COPIES: install Pillow (pip install pillow)')

def sketch(src, dst, size, pos, ink, erase=(), minlen=70, eps=1.6):  # contour drawing of the exact inset crop, as even 2 px lines (needs opencv): smooth away texture, Canny, drop short specks
    import cv2, numpy as np
    w, h = size; im = cv2.imread(src); k = max(w / im.shape[1], h / im.shape[0])
    im = cv2.resize(im, (round(im.shape[1] * k), round(im.shape[0] * k)), interpolation=cv2.INTER_AREA)
    px, py = [float(v.strip('%')) / 100 for v in pos.split()]
    x0, y0 = round((im.shape[1] - w) * px), round((im.shape[0] - h) * py); c = im[y0:y0 + h, x0:x0 + w]
    for _ in range(3): c = cv2.bilateralFilter(c, 9, 50, 9)
    e = cv2.Canny(cv2.GaussianBlur(c, (0, 0), 1.8), 10, 42, L2gradient=True)
    for poly in erase: cv2.fillPoly(e, [np.array(poly, np.int32)], 0)   # areas of pure texture (blanket, curtain) the contour finder cannot draw cleanly
    cs, _ = cv2.findContours(e, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE); big = np.zeros((h * 3, w * 3), np.uint8)
    for cn in cs:                                 # each thin edge becomes a simplified polyline: straight where the room is straight, no pixel wobble
        if len(cn) < 2 * minlen: continue         # a contour runs along a thin edge and back, so its length is twice the edge's
        cv2.polylines(big, [(cv2.approxPolyDP(cn, eps, True) * 3).astype(np.int32)], True, 255, 6, cv2.LINE_AA)
    a = cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA)
    r, g, b_ = [int(ink[i:i + 2], 16) for i in (1, 3, 5)]
    cv2.imwrite(dst, np.dstack([np.full_like(a, b_), np.full_like(a, g), np.full_like(a, r), a]))

def md(s):  # *x* -> <i>x</i>, | -> <br>
    s = re.sub(r'(?<=\w)-(?=\w)', '\x01', s)
    # digits and Latin letters come from the Latin face, which is thinner than the Armenian one: their own stroke (--ns)
    s = re.sub(r'[0-9A-Za-z]+(?: [0-9]+)*', lambda m: f'<span class="n">{m.group(0)}</span>', s)
    s = s.replace('\x01', '<span class="hy">-</span>')   # the display face's hyphen is tiny: widened in the headline
    s = re.sub(r'\*(.+?)\*', r'<i>\1</i>', s).replace('|', '<br>')
    # the Armenian question mark fuses with the letter under it at small sizes: set it larger, raised, with air
    return s.replace('՞', '<span class="q">՞</span>')

CSS = ("html,body{margin:0;background:#1b1b1b}main{display:grid;grid-template-columns:repeat(NCOL,1080px);gap:0}"
 ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box;font-family:'Noto Sans Armenian',sans-serif;color:#fff;background:#333}.p *{box-sizing:border-box;margin:0}"
 ".a,.t{position:absolute}.t,.s{white-space:nowrap}.c{left:0;width:1080px;text-align:center}.p img{position:absolute;object-fit:cover;display:block}"
 ".stack{position:absolute;display:flex;flex-direction:column}"
 ".h{font-family:'Noto Serif Armenian',serif;font-stretch:88%;font-weight:400;line-height:1.14;letter-spacing:-.012em}.h i{font-style:italic}"
 ".q{font-size:1.3em;line-height:0;position:relative;top:.27em;margin:0 0 0 -.04em;font-weight:700}"
 ".lab{font-size:24px;font-weight:600;letter-spacing:.14em;text-transform:uppercase}"
 ".sub{font-size:36px;font-weight:500;line-height:1.3}"
 ".pill{display:inline-block;border:1.8px solid currentColor;border-radius:999px;padding:12px 44px 16px;font-size:32px;font-weight:600;letter-spacing:.04em}")

def theme_css(b):   # the brand's OWN look: type family, weight, width, what "*word*" means
    if b.get('head_font') == 'sans':
        return (f".h{{font-family:'Noto Sans Armenian',sans-serif;font-stretch:{b.get('head_stretch', 85)}%;font-weight:{b.get('head_weight', 300)};line-height:1.16;letter-spacing:-.005em}}"
                f".h i{{font-style:normal;font-weight:{b.get('head_strong', 600)}}}.sub{{font-weight:{b.get('sub_weight', 400)};font-stretch:90%}}.lab{{font-weight:500;letter-spacing:.2em}}")
    if b.get('head_font') == 'display':   # one of Aram's own Armenian display fonts (fonts/*.ttf, caps designs) + its matched Latin partner
        return (f"@font-face{{font-family:'AramHead';src:url('head.ttf');unicode-range:U+0530-058F,U+002D}}"   # the hyphen too: Train One draws it as two strokes, which reads as '='
                f".h{{font-family:'AramHead','{b.get('head_latin', 'Train One')}',sans-serif;font-stretch:100%;font-weight:400;line-height:{b.get('head_lh', 1.16)};letter-spacing:{b.get('head_track', '.02em')}}}"
                ".h{-webkit-text-stroke:var(--hs,0px) currentColor}.h i{font-style:normal;color:var(--acc,inherit);font-size:var(--as,1em)}.h .n{-webkit-text-stroke:var(--ns,0px) currentColor}.h .hy{display:inline-block;transform:scaleX(1.5);margin:0 .09em}.q{font-size:1em;top:-.1em;margin:0 .08em 0 -.06em;font-weight:400}.sub{font-weight:400;font-stretch:90%}.lab{font-weight:500;letter-spacing:.2em}")
    if b.get('head_font') == 'serif-caps':   # light serif in spaced capitals (type the capitals by hand), a quiet sans second line; "*word*" = the accent colour, not a slant
        return (f".h{{font-family:'Noto Serif Armenian',serif;font-stretch:100%;font-weight:{b.get('head_weight', 300)};line-height:{b.get('head_lh', 1.3)};letter-spacing:{b.get('head_track', '.09em')}}}"
                ".h{-webkit-text-stroke:var(--hs,0px) currentColor}.h i{font-style:normal;color:var(--acc,inherit)}.q{font-size:1em;top:0;margin:0 -.06em 0 -.02em;font-weight:400}.sub{font-weight:400;letter-spacing:.01em}.lab{font-weight:500;letter-spacing:.24em}")
    return ''

def ln(x, y, w, h=1.8, c='#fff', o=.9): return f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{c};opacity:{o}"></div>'

def photo_layer(src, k, tone, pos):
    top, th, bot, bh, mid = tone.get('top', .7), tone.get('th', 44), tone.get('bot', .6), tone.get('bh', 26), tone.get('mid', .03)
    return (f'<img src="{src}.jpg" style="left:0;top:0;width:1080px;height:1350px;object-position:{pos}">'
     f'<div class="a" style="inset:0;background:rgba({k},{mid})"></div>'
     f'<div class="a" style="inset:0;background:linear-gradient(180deg,rgba({k},{top}) 0%,rgba({k},{top * .78}) {th * .55}%,rgba({k},0) {th}%)"></div>'
     f'<div class="a" style="inset:0;background:linear-gradient(0deg,rgba({k},{bot}) 0%,rgba({k},0) {bh}%)"></div>')

def stack(p, c, b={}):
    if 'type_blocks' in p:
        blocks = p['type_blocks']
        if not isinstance(blocks, list) or not 1 <= len(blocks) <= 5 or sum(isinstance(q, dict) and q.get('role') == 'head' for q in blocks) != 1:
            raise ValueError('type_blocks needs 1-5 blocks and exactly one head')
        out = ''
        for q in blocks:
            role = q['role']; x, y, w = q['box']; size = q['size']
            align = q.get('align', 'left'); color = q.get('ink', p.get('ink', c))
            if role not in ('head', 'sub', 'label') or align not in ('left','center','right'):
                raise ValueError('invalid type block role or alignment')
            if any(type(v) is not int for v in (x,y,w,size)) or not (56 <= x < 1024 and 40 <= y < 1300 and 1 <= w <= 1024-x and 22 <= size <= 180):
                raise ValueError('invalid type block bounds')
            if not isinstance(color, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', color):
                raise ValueError('type block ink must be a hex color')
            if not isinstance(q.get('text'), str) or not q['text'].strip():
                raise ValueError('empty type block')
            cl = {'head':'h','sub':'sub','label':'lab'}[role]
            out += f'<div class="t s {cl}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;text-align:{align};color:{color};white-space:normal">{md(html_lib.escape(q["text"]))}</div>'
        return out
    al, y = p.get('align', b.get('align', 'center')), p.get('y', 150)
    box = ('left:0;width:1080px;align-items:center;text-align:center' if al == 'center' else 'left:76px;width:928px;align-items:flex-start;text-align:left')
    if p.get('box'): box, y = f'left:{p["box"][0]}px;width:{p["box"][2]}px;align-items:flex-start;text-align:left', p['box'][1]   # [x, y, width]: text set on a real line of the picture
    c = p.get('ink', c)
    anchor = f'bottom:{1350 - y}px' if p.get('anchor') == 'bottom' else f'top:{y}px'
    out = f'<div class="stack" style="{anchor};{box};color:{c}">'
    if p.get('label'): out += f'<div class="s lab" style="margin-bottom:22px">{p["label"]}</div>'
    out += f'<div class="s h" style="font-size:{p.get("size", 80)}px">{md(p["head"])}</div>'
    if p.get('sub'): out += f'<div class="s sub" style="margin-top:22px;font-size:{p.get("sub_size", 36)}px">{md(p["sub"])}</div>'
    return out + '</div>'

def chrome(p, b, c):
    out = ''
    c = p.get('chrome_ink', c)
    if p.get('brand', True) is not False and b.get('name_style') == 'vertical':
        out += f'<div class="t lab" style="left:{p.get("brand_x", 88)}px;top:{p.get("brand_top", 76)}px;font-size:22px;transform-origin:0 0;transform:rotate(90deg);color:{p.get("brand_ink", c)}">{b["name"]}</div>'
    elif p.get('brand', True) is not False and b.get('name_style') == 'toprow':   # a fine top row: studio name left, slide counter right
        out += f'<div class="t lab" style="left:76px;top:{p.get("brand_y", 72)}px;font-size:{b.get("top_px", 22)}px;color:{p.get("brand_ink", c)}{";text-transform:none;letter-spacing:.02em;font-weight:800" if b.get("name_case") == "keep" else ""}">{b["name"]}</div>'
        if p.get('count'): out += f'<div class="t lab" style="right:76px;top:{p.get("brand_y", 72)}px;font-size:{b.get("top_px", 22)}px;color:{p.get("brand_ink", c)}">{p["count"]}</div>'
    elif p.get('brand', True) is not False:
        out += f'<div class="t c" style="top:{p.get("brand_y", 74)}px;font-family:\'Noto Serif Armenian\',serif;font-weight:500;font-size:27px;letter-spacing:.22em;color:{p.get("brand_ink", c)}">{b["name"]}</div>'
    l, r = p.get('foot', b.get('foot', ['', '']))
    if l: out += f'<div class="t lab" style="left:{p.get("foot_x", b.get("foot_x", 76))}px;top:1232px;font-size:{p.get("foot_px", b.get("foot_px", 26))}px;color:{p.get("foot_ink", c)}">{l}</div>'
    if r: out += f'<div class="t lab" style="right:76px;top:1232px;font-size:{p.get("foot_px", b.get("foot_px", 26))}px;color:{p.get("foot_ink", c)}">{r}</div>'
    pill_style = ('background:' + p['cta_bg'] + ';color:' + p.get('cta_ink', '#fff') + ';border-color:' + p['cta_bg']) if p.get('cta_bg') else ''   # a filled pill reads at 320 px
    if p.get('cta'): out += (f'<div class="t" style="left:{p["cta_x"]}px;top:1212px;color:{c}"><span class="pill" style="{pill_style}">{p["cta"]}</span></div>' if p.get('cta_x') is not None
                             else f'<div class="t c" style="top:1212px;color:{c}"><span class="pill">{p["cta"]}</span></div>')   # cta_x: the pill on the brand's own left edge
    return out

def extras(p, c):
    out = ''
    g = p.get('grid')                         # hairlines that sit on the picture's OWN lines: {"x":[..],"y":[..],"dots":[[x,y],..]}
    if g:
        gc = g.get('ink', c)
        y0, y1 = g.get('span', [0, 1350])   # lines may stop before a label
        for x in g.get('x', []): out += ln(x, y0, 1.2, y1 - y0, gc, .55)
        for y in g.get('y', []): out += ln(0, y, 1080, 1.2, gc, .55)
        for x, y in g.get('dots', [[x, y] for x in g.get('x', []) for y in g.get('y', [])]):
            out += f'<div class="a" style="left:{x - 3}px;top:{y - 3}px;width:7px;height:7px;border-radius:50%;background:{gc}"></div>'
    for x, y, w, h in p.get('brackets', []):   # corner brackets round the thing the post talks about
        for cx, cy, dx, dy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
            out += ln(cx if dx > 0 else cx - 46, cy, 46, c=c) + ln(cx, cy if dy > 0 else cy - 46, 1.8, 46, c=c)
    for x1, y1, x2, y2, *sw in p.get('lines', []):   # hairline drawing: horizontal or vertical strokes; an optional fifth number is that line's own weight
        sw = sw[0] if sw else p.get('stroke', 1.6)
        out += ln(min(x1, x2) - (sw / 2 if x1 == x2 else 0), min(y1, y2) - (sw / 2 if y1 == y2 else 0), max(abs(x2 - x1), sw), max(abs(y2 - y1), sw), c, .95)
    for x, y, size, txt, *ink in p.get('texts', []):   # small labels inside a diagram: [x, y, size, text, optional ink]
        out += f'<div class="t lab" style="left:{x}px;top:{y}px;font-size:{size}px;color:{ink[0] if ink else c}">{txt}</div>'
    m = p.get('measure')                      # a true dimension line: {"x":1004,"top":208,"bottom":1062,"label":"հատակ"}
    if m:
        x, t, bt = m['x'], m['top'], m['bottom']
        c = m.get('ink', c)
        ms = m.get('size', 24)
        out += ln(x, t, 1.8, bt - t, c) + ln(x - 17, t, 36, 1.8, c) + ln(x - 17, bt, 36, 1.8, c)
        side = (lambda: f'left:{x + 30}px') if m.get('side') == 'right' else (lambda: f'right:{1080 - x + 30}px')
        if m.get('label'): out += f'<div class="t lab" style="{side()};top:{bt - ms * .62:.0f}px;font-size:{ms}px;color:{c}">{m["label"]}</div>'
        if m.get('top_label'): out += f'<div class="t lab" style="{side()};top:{t - ms * .62:.0f}px;font-size:{ms}px;color:{c}">{m["top_label"]}</div>'
    for i, (w, under) in enumerate(p.get('rings', [])):   # up to three overlapping rings, one word in each
        cx, cy = [(540, 572), (356, 872), (724, 872)][i]
        out += (f'<div class="a" style="left:{cx - 200}px;top:{cy - 200}px;width:400px;height:400px;border-radius:50%;border:1.8px solid rgba(255,255,255,.9)"></div>'
         f'<div class="t h" style="left:{cx - 200}px;width:400px;text-align:center;top:{cy - 64}px;font-size:54px;font-style:italic">{w}</div>'
         f'<div class="t lab" style="left:{cx - 200}px;width:400px;text-align:center;top:{cy + 18}px;font-size:22px">{under}</div>')
    d = p.get('drape')                        # one hairline curve hanging from the top like a swag of cloth: {"d":"M-20 0 C 300 260, 760 260, 1100 40","ink":"#D9A9A0"}
    if d: out += f'<svg class="a" style="left:0;top:0" width="1080" height="1350" viewBox="0 0 1080 1350" fill="none"><path d="{d["d"]}" stroke="{d.get("ink", c)}" stroke-width="{d.get("w", 1.6)}" stroke-dasharray="{d.get("dash", "none")}" stroke-linecap="round"/></svg>'
    mn = p.get('menu')                        # a short list set like a menu, hairlines between: {"x":76,"y":640,"w":360,"items":["…"],"size":34,"gap":74}
    if mn:
        for i, it in enumerate(mn['items']):
            yy = mn['y'] + i * mn.get('gap', 74)
            out += ln(mn['x'], yy, mn['w'], 1.2, mn.get('rule', c), .5) + f'<div class="t sub" style="left:{mn["x"]}px;top:{yy + 16}px;font-size:{mn.get("size", 34)}px;color:{c}">{it}</div>'
        out += ln(mn['x'], mn['y'] + len(mn['items']) * mn.get('gap', 74), mn['w'], 1.2, mn.get('rule', c), .5)
    tk = p.get('ticket')                      # a boarding pass laid on the photo (GoTravel): {"y":900,"h":260,"from":["EVN","Երևան"],"to":["BUD","Բուդապեշտ"],"cells":[["ՕՐ","5"],["ԳԻՆԸ","410 €"]],"head":"GO TRAVEL"}
    if tk:
        x, y, w, h = tk.get('x', 76), tk['y'], tk.get('w', 928), tk.get('h', 260)
        bg, ink, acc, hot = tk.get('bg', '#FBF6EE'), tk.get('ink', '#1D2433'), tk.get('acc', '#2FA84F'), tk.get('hot', '#F2490C')
        sx = x + round(w * tk.get('stub', .66))   # the perforation
        cut = f'radial-gradient(circle 20px at {sx - x}px 0,transparent 19px,#000 20px),radial-gradient(circle 20px at {sx - x}px 100%,transparent 19px,#000 20px)'
        out += (f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:20px;background:{bg};-webkit-mask:{cut};-webkit-mask-composite:source-in;mask:{cut};mask-composite:intersect"></div>'
                f'<div class="a" style="left:{sx - 1}px;top:{y + 30}px;width:2px;height:{h - 60}px;background:repeating-linear-gradient(180deg,{ink} 0 9px,transparent 9px 18px);opacity:.35"></div>')
        code = "font-family:'Squada One',sans-serif;letter-spacing:.02em;line-height:1"
        top = y + 32
        if tk.get('head'): out += f'<div class="t lab" style="left:{x + 40}px;top:{top}px;font-size:22px;color:{hot}">{tk["head"]}</div>'; top += 52
        cy = top + tk.get('code_px', 96) // 2
        f, t = tk.get('from'), tk.get('to')
        if f and t:
            out += (f'<div class="t" style="left:{x + 40}px;top:{top}px;font-size:{tk.get("code_px", 96)}px;{code};color:{ink}">{f[0]}</div>'
                    f'<div class="t" style="right:{1080 - sx + 40}px;top:{top}px;font-size:{tk.get("code_px", 96)}px;{code};color:{ink};text-align:right">{t[0]}</div>'
                    f'<div class="t lab" style="left:{x + 40}px;top:{top + tk.get("code_px", 96) + 14}px;font-size:22px;color:{ink};opacity:.7">{f[1]}</div>'
                    f'<div class="t lab" style="right:{1080 - sx + 40}px;top:{top + tk.get("code_px", 96) + 14}px;font-size:22px;color:{ink};opacity:.7;text-align:right">{t[1]}</div>')
            a0, a1 = x + 40 + tk.get('route', [150, 150])[0], sx - 40 - tk.get('route', [150, 150])[1]   # the dotted route between the two codes, the logo's green paper plane in its middle
            out += (f'<div class="a" style="left:{a0}px;top:{cy}px;width:{a1 - a0}px;height:3px;background:repeating-linear-gradient(90deg,{ink} 0 6px,transparent 6px 14px);opacity:.45"></div>'
                    f'<svg class="a" style="left:{(a0 + a1) // 2 - 26}px;top:{cy - 24}px" width="52" height="50" viewBox="0 0 52 50"><path d="M2 22 L50 3 L36 47 L24 30 Z" fill="{acc}"/><path d="M24 30 L50 3" stroke="{bg}" stroke-width="2"/></svg>')
        elif tk.get('big'):   # no route: one big line in the ticket's main field (a date, a hotel)
            out += f'<div class="t" style="left:{x + 40}px;top:{top}px;font-size:{tk.get("big_px", 64)}px;{code};color:{ink}">{tk["big"]}</div>'
            if tk.get('big_sub'): out += f'<div class="t lab" style="left:{x + 40}px;top:{top + tk.get("big_px", 64) + 14}px;font-size:22px;color:{ink};opacity:.7">{tk["big_sub"]}</div>'
        cells = tk.get('cells', [])
        ch = (h - 60) / max(len(cells), 1)
        for i, (lab, val) in enumerate(cells):
            yy = y + 30 + i * ch
            out += (f'<div class="t lab" style="left:{sx + 40}px;top:{yy + 6:.0f}px;font-size:22px;color:{ink};opacity:.7">{lab}</div>'
                    f'<div class="t" style="left:{sx + 40}px;top:{yy + 40:.0f}px;font-size:{tk.get("cell_px", 56)}px;{code};color:{hot if i == len(cells) - 1 else ink}">{val}</div>')
    for gc in (p.get('giftcards') or [p.get('giftcard')]):   # one card, or a pile of overlapping cards (POINTITI-style), drawn back to front
      out += giftcard_svg(gc, c) if gc else ''
    if p.get('note'): out += f'<div class="t lab c" style="top:{p.get("note_y", 1150)}px;color:{c}">{p["note"]}</div>'
    return out

def giftcard_svg(gc, c):
    out = ''
    # a flat gift card (MyGift): {"x":140,"y":560,"w":800,"h":500,"bg":"#FFFFFF","ribbon":"#6DCF39","tiles":5,"tilt":-6}; "bow_style": "rays" | "none"
    if gc:                                    # rounded card, a ribbon band, a bow of two flat loops, up to 5 blank tiles = the brands still to be chosen (never real logos)
        x, y, w, h = gc['x'], gc['y'], gc['w'], gc['h']; r = gc.get('r', 40); rb = gc.get('ribbon', c); bx = x + round(w * gc.get('band', .28)); bw = gc.get('band_w', 54)
        n = gc.get('tiles', 0); ts = gc.get('tile_px', 92); gap = gc.get('tile_gap', 22); tx0 = x + w - 48 - n * ts - (n - 1) * gap; ty = y + h - 48 - ts
        tiles = ''.join(f'<rect x="{tx0 + i * (ts + gap)}" y="{ty}" width="{ts}" height="{ts}" rx="18" fill="{gc.get("tile", "#EEEEEE")}"/>' for i in range(n))
        pk = gc.get('pick')                   # one tile chosen (0-based): filled with the ribbon colour and a check, the rest stay open
        if pk is not None:
            px_ = tx0 + pk * (ts + gap)
            tiles += (f'<rect x="{px_}" y="{ty}" width="{ts}" height="{ts}" rx="18" fill="{rb}"/>'
                      f'<path d="M{px_ + ts * .27} {ty + ts * .52} L{px_ + ts * .44} {ty + ts * .68} L{px_ + ts * .74} {ty + ts * .34}" fill="none" stroke="#FFFFFF" stroke-width="{ts * .11}" stroke-linecap="round" stroke-linejoin="round"/>')
        k = gc.get('bow', 1.0); cx = bx + bw / 2; cy = (y + round(h * gc['hband']) + gc.get('hband_w', 30) / 2) if gc.get('bow_at') == 'cross' and gc.get('hband') is not None else y + 4   # a real bow: two loops leaning out, a knot, two ribbon tails
        loop = lambda sgn: (f'<path fill-rule="evenodd" fill="{rb}" d="M{cx} {cy} C {cx + sgn * 40 * k} {cy - 110 * k}, {cx + sgn * 150 * k} {cy - 100 * k}, {cx + sgn * 140 * k} {cy - 30 * k} C {cx + sgn * 132 * k} {cy + 10 * k}, {cx + sgn * 60 * k} {cy + 8 * k}, {cx} {cy} Z '
                            + ('' if gc.get('bow_solid') else f'M{cx + sgn * 22 * k} {cy - 12 * k} C {cx + sgn * 50 * k} {cy - 74 * k}, {cx + sgn * 118 * k} {cy - 70 * k}, {cx + sgn * 112 * k} {cy - 32 * k} C {cx + sgn * 106 * k} {cy - 10 * k}, {cx + sgn * 60 * k} {cy - 6 * k}, {cx + sgn * 22 * k} {cy - 12 * k} Z') + '"/>')
        tail = lambda sgn: f'<path fill="{rb}" d="M{cx - sgn * 8 * k} {cy + 6} C {cx + sgn * 20 * k} {cy + 50 * k}, {cx + sgn * 50 * k} {cy + 80 * k}, {cx + sgn * 80 * k} {cy + 118 * k} L{cx + sgn * 62 * k} {cy + 100 * k} L{cx + sgn * 46 * k} {cy + 128 * k} C {cx + sgn * 26 * k} {cy + 90 * k}, {cx + sgn * 8 * k} {cy + 50 * k}, {cx - sgn * 14 * k} {cy + 18 * k} Z"/>'
        bow = loop(-1) + loop(1) + tail(-1) + tail(1) + f'<rect x="{cx - 24 * k}" y="{cy - 24 * k}" width="{48 * k}" height="{44 * k}" rx="{12 * k}" fill="{rb}"/>'
        if gc.get('bow_style') == 'rays':      # a bow as flat bars radiating from the knot (POINTITI reference)
            nr = gc.get('rays', 7); bow = ''.join(f'<rect x="{cx - 9 * k}" y="{cy - 120 * k}" width="{18 * k}" height="{120 * k}" rx="{9 * k}" fill="{rb}" transform="rotate({-75 + i * 150 / (nr - 1):.1f} {cx} {cy})"/>' for i in range(nr))
        if gc.get('bow_style') == 'none': bow = ''
        out += (f'<svg class="a" style="left:0;top:0;transform:rotate({gc.get("tilt", 0)}deg);transform-origin:{x + w / 2}px {y + h / 2}px" width="1080" height="1350" viewBox="0 0 1080 1350">'
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{gc.get("bg", "#FFFFFF")}"/>'
                f'<rect x="{bx}" y="{y}" width="{bw}" height="{h}" fill="{rb}"/>'
                + (f'<rect x="{x}" y="{y + round(h * gc["hband"])}" width="{w}" height="{gc.get("hband_w", 30)}" fill="{rb}"/>' if gc.get('hband') is not None else '')   # the ribbon also wraps the card across
                + f'{tiles}{bow}</svg>')
        if gc.get('label'):                    # text printed ON the card (the brand's wordmark), turning with it
            out += (f'<div class="t" style="left:{x + round(w * gc.get("band", .28)) + bw + gc.get("label_gap", 110)}px;top:{y + 48}px;font-size:{gc.get("label_px", 52)}px;font-weight:800;letter-spacing:-.01em;color:{gc.get("label_ink", rb)};'
                    f'transform:rotate({gc.get("tilt", 0)}deg);transform-origin:{x + w / 2 - (x + round(w * gc.get("band", .28)) + bw + gc.get("label_gap", 110))}px {y + h / 2 - y - 48}px">{gc["label"]}</div>')
    return out

def post(p, b):
    if p['t'] == 'photo':
        k = p.get('tone_rgb', b['tone'])
        return '<div class="p">' + photo_layer(p['photo'], k, p.get('tone', {}), p.get('pos', '50% 50%')) + ''.join(f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{col}"></div>' for x, y, w, h, col in p.get('panels', [])) + chrome(p, b, '#fff') + stack(p, '#fff', b) + extras(p, '#fff') + '</div>'
    if p['t'] == 'flat':
        c = p.get('ink', b['ink']); out = f'<div class="p" style="background:{p.get("bg", b["flat"])};color:{c}">'
        out += ''.join(f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{col};border-radius:{p.get("panel_r", 0)}px"></div>' for x, y, w, h, col in p.get('panels', []))   # flat shapes on the field (a paper slip, a note)
        ins = p.get('inset')                  # {"photo":"own2","box":[110,190,860,500],"pos":"50% 62%"}
        if ins:
            x, y, w, h = ins['box']
            if ins.get('src'):                   # an exact part of the photo, in the photo's own pixels: [x, y, width, height]
                X, Y, W, H = ins['src']; sc = w / W
                out += f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;overflow:hidden"><img src="{ins["photo"]}.jpg" style="left:{-X * sc}px;top:{-Y * sc}px;width:{ins["nat"][0] * sc}px;height:{ins["nat"][1] * sc}px"></div>'
            else: out += f'<img src="{ins["photo"]}.jpg" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;object-position:{ins.get("pos", "50% 50%")}">'
            if ins.get('sketch'):                # the left part of the inset as a line drawing of the SAME photo, the rest as the photo: "drawing becomes room"
                sx = round(w * ins['sketch'])
                if ins.get('draw'):             # a drawing made by hand over the photo, in the photo's own pixels: a few clean strokes on the object's real edges. An automatic trace was rejected three times as "a filter".
                    def path(d):
                        P = d['p']
                        if not d.get('c'): return 'M' + ' L'.join(f'{a} {b_}' for a, b_ in P)
                        Q = [P[0]] + P + [P[-1]]; o = f'M{P[0][0]} {P[0][1]}'
                        for i in range(1, len(Q) - 2):
                            p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
                            o += f' C{p1[0] + (p2[0] - p0[0]) / 6:.1f} {p1[1] + (p2[1] - p0[1]) / 6:.1f} {p2[0] - (p3[0] - p1[0]) / 6:.1f} {p2[1] - (p3[1] - p1[1]) / 6:.1f} {p2[0]} {p2[1]}'
                        return o
                    lines_ = f'<svg class="a" style="left:0;top:0" width="{sx}" height="{h}" viewBox="{X} {Y} {sx / sc} {h / sc}" fill="none" stroke="{c}" stroke-width="{ins.get("draw_w", 2.4) / sc}" stroke-linecap="round" stroke-linejoin="round">' + ''.join(f'<path d="{path(d)}"/>' for d in ins['draw']) + '</svg>'
                else: lines_ = f'<img src="{ins["photo"]}-lines.png" style="left:0;top:0;width:{w}px;height:{h}px">'
                out += (f'<div class="a" style="left:{x}px;top:{y}px;width:{sx}px;height:{h}px;overflow:hidden;background:{p.get("bg", b["flat"])}">{lines_}</div>'
                        + ln(x + sx, y - 22, 1.8, h + 44, c) + f'<div class="a" style="left:{x + sx - 4}px;top:{y - 26}px;width:9px;height:9px;border-radius:50%;background:{c}"></div><div class="a" style="left:{x + sx - 4}px;top:{y + h + 18}px;width:9px;height:9px;border-radius:50%;background:{c}"></div>')
            for cx, cy, dx, dy in ((x - 22, y - 22, 1, 1), (x + w + 22, y - 22, -1, 1), (x - 22, y + h + 22, 1, -1), (x + w + 22, y + h + 22, -1, -1)) if ins.get('marks', True) else ():
                out += ln(cx if dx > 0 else cx - 46, cy, 46, c=c) + ln(cx, cy if dy > 0 else cy - 46, 1.8, 46, c=c)
        if p.get('rule_y'): out += ln(490, p['rule_y'], 100, 1.6, c, .7)
        if p.get('type_over'): return out + extras(p, c) + chrome(p, b, c) + stack(p, c, b) + '</div>'   # the words printed ON the object (wrapped-box reference)
        return out + chrome(p, b, c) + stack(p, c, b) + extras(p, c) + '</div>'
    raise SystemExit('unknown template ' + p['t'])

def main():
    if len(sys.argv) < 3: raise SystemExit(__doc__ or 'usage: make.py <brand> <week>')
    brand, week = sys.argv[1], sys.argv[2]
    B = L + f'brands/{brand}/'; b = json.load(open(B + 'brand.json')); wfile = B + f'weeks/{week}.json'; w = json.load(open(wfile))
    OUT = B + f'kit-{week}/'
    if os.path.exists(OUT + 'posts') and '--again' not in sys.argv: raise SystemExit(f'{OUT}posts exists: a delivered version is never overwritten. Use a new week name (…-b) or --again while still working on it.')
    os.makedirs(OUT, exist_ok=True)
    posts = w['posts']
    for p in posts:
        for n in filter(None, [p.get('photo'), (p.get('inset') or {}).get('photo')]): 
            own = L + b['photos'] + f'/{n}.jpg'   # only the brand's approved photo folder (onboarding O3); never a silent fallback to another folder
            if not os.path.exists(own): raise SystemExit(f'photo {n} is not in {b["photos"]}: a post uses only the brand\'s approved photos')
            shutil.copy(own, OUT + n + '.jpg')
    for p in posts:
        ins = p.get('inset') or {}
        if ins.get('src'):
            from PIL import Image; ins['nat'] = Image.open(OUT + ins['photo'] + '.jpg').size
        if ins.get('sketch') and not ins.get('draw'): sketch(OUT + ins['photo'] + '.jpg', OUT + ins['photo'] + '-lines.png', ins['box'][2:], ins.get('pos', '50% 50%'), p.get('ink', b['ink']), ins.get('sketch_erase', ()))
    if b.get('head_file'): shutil.copy(L + b['head_file'], OUT + 'head.ttf')
    html = ('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="' + os.path.relpath(L + 'fonts/google/fonts.css', OUT) + '"><style>'   # the repo's own copies of the Noto / Train One / Imperial Script / Squada One files: no network needed
     + CSS.replace('NCOL', str(len(posts))) + theme_css(b) + f'</style><main data-hmin="{b.get("head_px", [56, 92])[0]}" data-hmax="{b.get("head_px", [56, 92])[1]}">' + ''.join(f'<div style="display:contents;--acc:{p.get("accent", b.get("head_accent", "inherit"))};--hs:{p.get("head_stroke", 0)}px;--ns:{p.get("num_stroke", 0)}px;--as:{p.get("accent_size", 1)}em">' + post(p, b) + '</div>' for p in posts) + '</main><script>document.fonts.ready.then(()=>{window.READY=true})</script></html>')
    open(OUT + 'index.html', 'w').write(html)
    json.dump([p['name'] for p in posts], open(OUT + 'names.json', 'w'))
    r = subprocess.run(['node', L + 'kit/shot.mjs', OUT], cwd=NODE_CWD, capture_output=True, text=True)
    open(OUT + 'checks.txt', 'w').write(r.stdout + r.stderr)
    os.makedirs(OUT + 'small', exist_ok=True)
    for p in posts: small(OUT + f'posts/{p["name"]}.jpg', OUT + f'small/{p["name"]}.jpg')
    import quality   # the judges text comes from the ONE quality system
    fmt = 'carousel' if len(posts) > 1 else ('simple' if all(p.get('t') == 'flat' for p in posts) else 'picture')
    plan = '\n'.join(f'- {p["name"]}: {p.get("plan", "(no plan line)")}' + (f'  [own wording: {p["own"]}]' if p.get('own') else '') for p in posts)
    open(OUT + 'judges.md', 'w').write(quality.judges_markdown(fmt, [OUT + f'posts/{p["name"]}.jpg' for p in posts], L + b.get('refs', '') if b.get('refs') else 'none recorded', OUT + 'small/', L + b['photos'] + '/') + f'\nPlan lines:\n{plan}\n')
    if os.environ.get('ARAM_STAGE') != 'flow-build':
        open(OUT + 'NOT-FOR-DELIVERY.txt', 'w').write('Rendered by hand with kit/make.py: a debug or trial render. Production posts come only from kit/aram_flow.py (AGENTS.md).\n')
    bad = [l for l in r.stdout.splitlines() if '<--' in l]
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr)
    for l in bad: print(l)
    print('out:', OUT + ('' if os.environ.get('ARAM_STAGE') == 'flow-build' else '   (debug render: NOT FOR DELIVERY)'))
    sys.exit(1 if bad or r.returncode else 0)

if __name__ == '__main__': main()
