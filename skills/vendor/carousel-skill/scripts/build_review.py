#!/usr/bin/env python3
"""Build a self-contained HTML review page: swipeable deck + captions + alt text.

Images and fonts are embedded as data URIs, so the file works offline and can be
sent to a reviewer as a single attachment.

Usage: python3 build_review.py card_script.json png_dir out.html [label]
"""
import base64
import html
import json
import pathlib
import sys

import brand as brandcfg


def _lum(hexcol):
    h = hexcol.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    ch = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        ch.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]


def chrome(cfg):
    """Page chrome derived from the lightest theme, so the review page picks up
    the brand without needing its own config block."""
    themes = cfg["themes"]
    name = max(themes, key=lambda k: _lum(themes[k]["bg"]))
    t = themes[name]
    return {"bg": t["bg"], "ink": t["fg"], "accent": t["accent"], "muted": t["muted"],
            "rule": t["rule"]}


def font_css(cfg):
    fd = brandcfg.font_dir(cfg)
    fam = cfg["type"].get("body_family", "DM Sans")
    out = []
    for w in (400, 500, 600, 700, 800):
        f = fd / f"dm-sans-latin-{w}-normal.woff2"
        if f.exists():
            data = base64.b64encode(f.read_bytes()).decode()
            out.append(f"@font-face{{font-family:'{fam}';font-style:normal;font-weight:{w};"
                       f"src:url(data:font/woff2;base64,{data}) format('woff2');}}")
    return "".join(out), fam


def main():
    if len(sys.argv) < 4:
        print("usage: build_review.py card_script.json png_dir out.html [label]", file=sys.stderr)
        return 2

    try:
        cfg = brandcfg.load()
    except brandcfg.BrandError as e:
        print(f"ERROR  {e}", file=sys.stderr)
        return 2

    script = json.loads(pathlib.Path(sys.argv[1]).read_text())
    src = pathlib.Path(sys.argv[2])
    out = pathlib.Path(sys.argv[3])
    label = sys.argv[4] if len(sys.argv) > 4 else ""
    slug = script["meta"]["slug"]

    c = chrome(cfg)
    faces, fam = font_css(cfg)
    limits = cfg["caption_limits"]

    imgs = []
    for card in script["cards"]:
        f = src / f"{slug}-{card['n']:02d}.png"
        if not f.exists():
            print(f"ERROR  missing render: {f}", file=sys.stderr)
            return 1
        imgs.append(base64.b64encode(f.read_bytes()).decode())

    alt_text = script.get("alt_text", [])
    slides = "".join(
        f'<div class="slide"><img src="data:image/png;base64,{b}" alt="{html.escape(a)}"></div>'
        for b, a in zip(imgs, alt_text + [""] * len(imgs)))
    dots = "".join(f'<button class="dot" data-i="{i}" aria-label="Slide {i+1}"></button>'
                   for i in range(len(imgs)))
    alt_rows = "".join(
        f'<div class="altrow"><span class="altn">{i+1:02d}</span><span>{html.escape(a)}</span></div>'
        for i, a in enumerate(alt_text))

    cap_cards = ""
    for plat, cap in limits.items():
        text = script.get("captions", {}).get(plat, "")
        over = " over" if len(text) > cap else ""
        cap_cards += (f'<div class="card"><h2>{html.escape(plat)} caption</h2>'
                      f'<p>{html.escape(text)}</p>'
                      f'<div class="meta{over}">{len(text)} / {cap} characters</div></div>')

    meta = script["meta"]
    source_link = (f' &middot; <a href="{html.escape(meta["source_url"])}">source post</a>'
                   if meta.get("source_url") else "")
    angle = html.escape(str(meta.get("angle", "")).replace("_", " "))

    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(label or meta.get('source_title','Carousel'))} — carousel review</title>
<style>
{faces}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:'{fam}',system-ui,sans-serif;background:{c['bg']};color:{c['ink']};
     padding:38px 22px 70px;-webkit-font-smoothing:antialiased}}
.wrap{{max-width:960px;margin:0 auto}}
h1{{font-size:26px;font-weight:800;letter-spacing:-.02em;line-height:1.2}}
.sub{{font-size:15px;color:{c['muted']};margin-top:7px;font-weight:500}}
.sub a{{color:{c['accent']}}}
.stage{{margin-top:30px;display:flex;align-items:center;gap:18px;justify-content:center}}
.viewport{{width:420px;max-width:100%;aspect-ratio:4/5;overflow:hidden;border-radius:14px;
    box-shadow:0 14px 40px rgba(0,0,0,.18);position:relative;background:#fff;touch-action:pan-y}}
.track{{display:flex;height:100%;transition:transform .34s cubic-bezier(.4,0,.2,1)}}
.slide{{min-width:100%;height:100%}}
.slide img{{width:100%;height:100%;display:block;object-fit:contain}}
.nav{{width:46px;height:46px;border-radius:50%;border:none;background:#fff;cursor:pointer;
     box-shadow:0 3px 12px rgba(0,0,0,.16);font-size:19px;color:{c['ink']};flex:none;
     display:flex;align-items:center;justify-content:center;font-weight:700}}
.nav:disabled{{opacity:.28;cursor:default}}
.dots{{display:flex;gap:9px;justify-content:center;margin-top:22px}}
.dot{{width:9px;height:9px;border-radius:50%;border:none;background:{c['rule']};
     cursor:pointer;padding:0}}
.dot.on{{background:{c['accent']};transform:scale(1.3)}}
.count{{text-align:center;margin-top:13px;font-size:13px;font-weight:600;
     letter-spacing:.1em;color:{c['muted']}}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:52px}}
.card{{background:#fff;border-radius:13px;padding:24px 26px;border:1px solid {c['rule']}}}
.card h2{{font-size:12px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;
     color:{c['accent']};margin-bottom:14px}}
.card p{{font-size:14px;line-height:1.6;white-space:pre-wrap}}
.meta{{font-size:12px;color:{c['muted']};margin-top:14px;font-weight:600}}
.meta.over{{color:#C0392B}}
.altrow{{display:flex;gap:13px;font-size:13px;line-height:1.5;margin-bottom:10px}}
.altn{{font-weight:800;color:{c['accent']};flex:none}}
.full{{grid-column:1/-1}}
@media(max-width:700px){{.grid{{grid-template-columns:1fr}}.nav{{display:none}}}}
</style></head><body><div class="wrap">
<h1>{html.escape(meta.get('source_title','Carousel'))}</h1>
<div class="sub">{len(imgs)} slides &middot; 1080&times;1350 &middot; {html.escape(label)}
 &middot; angle: {angle}{source_link}</div>

<div class="stage">
  <button class="nav" id="prev" aria-label="Previous">&#8249;</button>
  <div class="viewport" id="vp"><div class="track" id="track">{slides}</div></div>
  <button class="nav" id="next" aria-label="Next">&#8250;</button>
</div>
<div class="dots" id="dots">{dots}</div>
<div class="count" id="count"></div>

<div class="grid">
  {cap_cards}
  <div class="card full"><h2>Alt text, per slide</h2>{alt_rows}</div>
</div>
</div>
<script>
const n={len(imgs)};let i=0;
const track=document.getElementById('track'),count=document.getElementById('count');
const dots=[...document.querySelectorAll('.dot')];
function go(k){{i=Math.max(0,Math.min(n-1,k));
  track.style.transform=`translateX(-${{i*100}}%)`;
  dots.forEach((d,j)=>d.classList.toggle('on',j===i));
  count.textContent=`${{String(i+1).padStart(2,'0')}} / ${{String(n).padStart(2,'0')}}`;
  document.getElementById('prev').disabled=i===0;
  document.getElementById('next').disabled=i===n-1;}}
document.getElementById('prev').onclick=()=>go(i-1);
document.getElementById('next').onclick=()=>go(i+1);
dots.forEach(d=>d.onclick=()=>go(+d.dataset.i));
document.addEventListener('keydown',e=>{{
  if(e.key==='ArrowRight')go(i+1); if(e.key==='ArrowLeft')go(i-1);}});
let x0=null;const vp=document.getElementById('vp');
vp.addEventListener('touchstart',e=>x0=e.touches[0].clientX,{{passive:true}});
vp.addEventListener('touchend',e=>{{if(x0===null)return;
  const dx=e.changedTouches[0].clientX-x0; if(Math.abs(dx)>42)go(dx<0?i+1:i-1); x0=null;}});
go(0);
</script></body></html>"""

    out.write_text(page)
    print(f"{out.name}  {out.stat().st_size/1024:.0f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
