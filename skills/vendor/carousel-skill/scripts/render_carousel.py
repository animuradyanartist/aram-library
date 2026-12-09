#!/usr/bin/env python3
"""Carousel renderer: card_script.json -> 1080x1350 PNGs + LinkedIn PDF.

Palette, type, and logo all come from brand.json. Nothing brand-specific
lives in this file.

Usage: python3 render_carousel.py card_script.json out_dir
"""
import base64
import json
import pathlib
import sys

import brand as brandcfg

W, H, PAD = 1080, 1350, 88

CFG = None          # populated in main()
THEMES = {}
LOGO_DIR = None
FONT_DIR = None


# ---------------------------------------------------------------- fonts

DM_WEIGHTS = (400, 500, 600, 700, 800)


def _face(family, path, weight_decl, fmt):
    data = base64.b64encode(path.read_bytes()).decode()
    return (f"@font-face{{font-family:'{family}';font-style:normal;"
            f"font-weight:{weight_decl};"
            f"src:url(data:font/{fmt};base64,{data}) format('{fmt}');}}")


def font_faces():
    """Embed every face as a data URI so rendering has no network dependency."""
    out = []
    for w in DM_WEIGHTS:
        f = FONT_DIR / f"dm-sans-latin-{w}-normal.woff2"
        if f.exists():
            out.append(_face(CFG["type"].get("body_family", "DM Sans"), f, w, "woff2"))

    hf = CFG["type"].get("headline_file")
    if hf:
        p = FONT_DIR / hf
        if not p.exists():
            raise SystemExit(f"type.headline_file not found: {p}")
        fmt = "truetype-variations" if p.suffix.lower() in (".ttf", ".otf") else "woff2"
        ext = "ttf" if fmt.startswith("truetype") else "woff2"
        out.append(_face(CFG["type"]["headline_family"], p,
                         CFG["type"].get("headline_weight_range", "100 900"), fmt)
                   .replace(f"font/{fmt}", f"font/{ext}"))
    # ARAM PATCH 1: any face from the brand config (Armenian fonts), absolute paths allowed
    for ff in CFG["type"].get("font_files", []):
        fp = pathlib.Path(ff["file"])
        fmt = "woff2" if fp.suffix.lower() == ".woff2" else "truetype"
        out.append(_face(ff["family"], fp, ff.get("weight", "100 900"), fmt)
                   .replace("font/truetype", "font/ttf"))
    if not out:
        raise SystemExit(f"no font files found in {FONT_DIR}")
    return "".join(out)


# ---------------------------------------------------------------- colour

def _lum(hexcol):
    """WCAG relative luminance."""
    h = hexcol.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    ch = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        ch.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]


def _contrast(a, b):
    la, lb = _lum(a), _lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def pick_logo(bg):
    """Choose the logo lockup that keeps both the wordmark and the coloured mark legible.

    Full colour is the default. It is abandoned only when the background sits close
    enough to the mark's own colour that the mark would disappear into it, which is
    what happens on a slide whose background *is* the brand accent. Because this is
    computed rather than a lookup table, adding a new background colour needs no
    logo work.
    """
    mark = CFG["logo"].get("mark_color")
    floor = CFG["logo"].get("min_mark_contrast", 1.7)
    full_ok = True if not mark else _contrast(mark, bg) >= floor
    tone = "light" if _lum(bg) < 0.35 else "dark"   # 'light' = light logo on a dark bg
    return f"{'fullcolor' if full_ok else 'mono'}-{tone}"


def logo_img(bg):
    if CFG["logo"].get("text"):   # ARAM PATCH 2: a brand without logo files is set as a live text wordmark
        return f"<div class='logo-text'>{esc(CFG['logo']['text'])}</div>"
    name = pick_logo(bg)
    data = base64.b64encode((LOGO_DIR / f"{name}.svg").read_bytes()).decode()
    alt = esc(CFG["brand"].get("name", "logo"))
    return (f"<img class='logo' alt='{alt}' data-variant='{name}' "
            f"src='data:image/svg+xml;base64,{data}'>")


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------------------------------------------------------------- layout

CSS = """
*{margin:0;padding:0;box-sizing:border-box;}
html,body{width:__W__px;height:__H__px;overflow:hidden;}
body{font-family:var(--body),sans-serif;-webkit-font-smoothing:antialiased;
     font-feature-settings:"ss01";}
.card{width:__W__px;height:__H__px;padding:__PAD__px;display:flex;flex-direction:column;
      position:relative;overflow:hidden;}
.top{display:flex;width:100%;justify-content:space-between;align-items:center;flex:none;gap:30px;}
.kicker{flex:1 1 auto;min-width:0;font-size:23px;font-weight:700;letter-spacing:.15em;text-transform:uppercase;}
.idx{flex:none;font-size:22px;font-weight:600;letter-spacing:.10em;font-variant-numeric:tabular-nums;}
.body-area{flex:1;display:flex;flex-direction:column;justify-content:center;
           padding:52px 0;min-height:0;}
.foot{flex:none;width:100%;display:flex;justify-content:space-between;align-items:center;gap:56px;}
.logo{height:__LOGO_H__px;width:auto;display:block;flex:none;}
.src{font-size:20px;font-weight:500;line-height:1.35;max-width:540px;text-align:right;margin-left:auto;}
h1{font-family:var(--head);font-weight:var(--hw);letter-spacing:-.028em;line-height:1.03;}
h2{font-family:var(--head);font-weight:var(--hw);letter-spacing:-.024em;line-height:1.06;}
p.body{font-weight:400;line-height:1.42;letter-spacing:-.004em;}
.rule{height:6px;width:104px;border-radius:3px;flex:none;}

/* cover */
.cover h1{font-size:calc(84px * var(--s) * var(--hs));}
.cover .sub{font-size:calc(31px * var(--s));font-weight:500;line-height:1.36;margin-top:38px;max-width:830px;}
.cover .rule{margin-bottom:44px;}
.swipe{display:flex;align-items:center;gap:13px;font-size:22px;font-weight:700;
       letter-spacing:.15em;text-transform:uppercase;}
.arc{position:absolute;right:-190px;top:-190px;width:620px;height:620px;
     border-radius:50%;border:2px solid;opacity:.30;}
.arc2{position:absolute;right:-100px;top:-100px;width:440px;height:440px;
      border-radius:50%;border:2px solid;opacity:.20;}

/* statement */
.statement h2{font-size:calc(63px * var(--s) * var(--hs));}
.statement p.body{font-size:calc(30px * var(--s));margin-top:34px;max-width:850px;}
.statement .rule{margin-bottom:38px;}

/* stat */
.stat{align-items:flex-start;}
.stat .val{font-family:var(--head);font-size:calc(250px * var(--s) * var(--hs));font-weight:var(--hw);letter-spacing:-.05em;line-height:.86;}
.stat .lab{font-size:calc(38px * var(--s));font-weight:600;line-height:1.26;margin-top:40px;
           max-width:830px;letter-spacing:-.012em;}

/* ranked */
.ranked h2{font-size:34px;font-weight:600;line-height:1.28;margin-bottom:44px;max-width:800px;}
.row{display:flex;align-items:center;gap:22px;margin-bottom:19px;}
.rlab{width:290px;font-size:26px;font-weight:600;flex:none;letter-spacing:-.008em;}
.bar{height:34px;border-radius:4px;flex:none;}
.rval{font-size:26px;font-weight:700;font-variant-numeric:tabular-nums;}

/* case */
.case h2{font-size:calc(56px * var(--s) * var(--hs));}
.case p.body{font-size:calc(28px * var(--s));margin-top:32px;max-width:850px;}
.quote{margin-top:44px;padding-left:32px;border-left:6px solid;}
.quote .q{font-size:calc(31px * var(--s));font-weight:600;line-height:1.32;letter-spacing:-.012em;}
.quote .a{font-size:23px;font-weight:500;margin-top:18px;}
.case .rule{margin-bottom:34px;}

/* list */
.list h2{font-size:calc(58px * var(--s) * var(--hs));margin-bottom:52px;}
.li{display:flex;gap:26px;margin-bottom:34px;align-items:flex-start;}
.num{font-size:26px;font-weight:800;font-variant-numeric:tabular-nums;flex:none;
     width:52px;height:52px;border-radius:50%;display:flex;align-items:center;
     justify-content:center;margin-top:2px;}
.li .t{font-size:calc(30px * var(--s));font-weight:500;line-height:1.34;padding-top:8px;}

/* cta */
.cta h2{font-size:calc(66px * var(--s) * var(--hs));}
.cta p.body{font-size:calc(29px * var(--s));margin-top:34px;max-width:820px;}
.btn{display:inline-flex;flex-direction:column;gap:7px;margin-top:52px;padding:28px 44px;
     border-radius:14px;align-self:flex-start;}
.btn .l{font-size:30px;font-weight:800;letter-spacing:-.01em;}
.btn .s{font-size:22px;font-weight:600;}
"""


def css():
    out = CSS + CFG.get("css_extra", "")   # ARAM PATCH 3: the brand's own look
    for k, v in (("__W__", W), ("__H__", H), ("__PAD__", PAD),
                 ("__LOGO_H__", CFG["logo"].get("height_px", 30))):
        out = out.replace(k, str(v))
    return out


def head(theme):
    t = THEMES[theme]
    ty = CFG["type"]
    body_fam = ty.get("body_family", "DM Sans")
    head_fam = ty.get("headline_family", body_fam)
    return (f"<style>{font_faces()}{css()}"
            f":root{{--s:1;--hs:{ty.get('headline_scale',1.0)};"
            f"--hw:{ty.get('headline_weight',800)};"
            f"--body:'{body_fam}';--head:'{head_fam}','{body_fam}',sans-serif;}}"
            f".card{{background:{t['bg']};color:{t['fg']};}}"
            f".kicker,.rval{{color:{t['accent']};}}"
            f".idx,.src,.quote .a,.btn .s{{color:{t['muted']};}}"
            f".rule,.num{{background:{t['accent']};}}"
            f".arc,.arc2,.quote{{border-color:{t['accent']};}}"
            f"</style>")


def top(card, total):
    k = (f"<div class='kicker'>{esc(card.get('kicker',''))}</div>"
         if card.get("kicker") else "<div></div>")
    return f"<div class='top'>{k}<div class='idx'>{card['n']:02d} / {total:02d}</div></div>"


def foot(card, t, cover=False):
    left = logo_img(THEMES[t]["bg"])
    if cover:
        right = (f"<div class='swipe'><span>{esc(CFG.get('labels', {}).get('swipe', 'Swipe'))}</span>"
                 "<svg width='30' height='16' viewBox='0 0 30 16' fill='none'>"
                 f"<path d='M0 8h27M21 2l6 6-6 6' stroke='{THEMES[t]['accent']}' "
                 "stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'/></svg></div>")
    else:
        right = f"<div class='src'>{esc(card['source'])}</div>" if card.get("source") else "<div></div>"
    return f"<div class='foot'>{left}{right}</div>"


def _fmt_values(items, spec):
    """Ranked-bar number format. Explicit spec wins; otherwise integers stay
    integers and decimals keep two places."""
    if spec:
        return [spec.format(i["value"]) for i in items]
    if all(float(i["value"]).is_integer() for i in items):
        return [f"{int(i['value'])}" for i in items]
    return [f"{float(i['value']):.2f}" for i in items]


def build(card, total):
    t = card["theme"]
    ty = card["type"]
    b = ""

    if ty == "cover":
        b = (f"<div class='rule'></div><h1>{esc(card['headline'])}</h1>"
             f"<div class='sub'>{esc(card['sub'])}</div>"
             f"<div class='arc'></div><div class='arc2'></div>")
    elif ty == "statement":
        b = (f"<div class='rule'></div><h2>{esc(card['headline'])}</h2>"
             f"<p class='body'>{esc(card['body'])}</p>")
    elif ty == "stat":
        b = (f"<div class='val'>{esc(card['value'])}</div>"
             f"<div class='lab'>{esc(card['label'])}</div>")
    elif ty == "ranked":
        items = card["items"]
        mx = max(i["value"] for i in items)
        labels = _fmt_values(items, card.get("value_format"))
        rows = ""
        for i, shown in zip(items, labels):
            wpx = int(360 * i["value"] / mx) + 60 if mx else 60
            if i.get("callout"):
                col = num = lab = THEMES[t]["fg"]; wt = 800
            elif i.get("highlight"):
                col = num = lab = THEMES[t]["accent"]; wt = 700
            else:
                col, num, lab, wt = THEMES[t]["rule"], THEMES[t]["muted"], THEMES[t]["muted"], 600
            rows += (f"<div class='row'><div class='rlab' style='color:{lab};font-weight:{wt}'>"
                     f"{esc(i['label'])}</div>"
                     f"<div class='bar' style='width:{wpx}px;background:{col}'></div>"
                     f"<div class='rval' style='color:{num}'>{esc(shown)}</div></div>")
        b = f"<h2>{esc(card['headline'])}</h2>{rows}"
    elif ty == "case":
        b = (f"<div class='rule'></div><h2>{esc(card['headline'])}</h2>"
             f"<p class='body'>{esc(card['body'])}</p>"
             f"<div class='quote'><div class='q'>{esc(card['quote'])}</div>"
             f"<div class='a'>&mdash; {esc(card['attribution'])}</div></div>")
    elif ty == "list":
        items = "".join(
            f"<div class='li'><div class='num' style='color:{THEMES[t]['bg']}'>{n}</div>"
            f"<div class='t'>{esc(x)}</div></div>"
            for n, x in enumerate(card["items"], 1))
        b = f"<h2>{esc(card['headline'])}</h2>{items}"
    elif ty == "cta":
        b = (f"<div class='rule'></div><h2>{esc(card['headline'])}</h2>"
             f"<p class='body'>{esc(card['body'])}</p>"
             f"<div class='btn' style='background:{THEMES[t]['accent']};color:{THEMES[t]['bg']}'>"
             f"<div class='l'>{esc(card['cta'])}</div>"
             f"<div class='s' style='color:{THEMES[t]['bg']};opacity:.72'>"
             f"{esc(card.get('cta_sub',''))}</div></div>")
    else:
        raise SystemExit(f"slide {card.get('n')}: unknown card type {ty!r}")

    ph = ""
    if card.get("photo_path"):   # ARAM PATCH 4: the brand's own photo behind a slide, with a scrim only where the text sits
        pp = pathlib.Path(card["photo_path"]); data = base64.b64encode(pp.read_bytes()).decode()
        k = card.get("scrim", .55); side = "0deg" if card.get("text_at", "bottom") == "bottom" else "180deg"
        ph = (f"<style>.card{{background:linear-gradient({side},{THEMES[t]['bg']} 0%,{THEMES[t]['bg']}{int(k*255):02x} 38%,{THEMES[t]['bg']}00 66%),"
              f"url(data:image/jpeg;base64,{data}) {card.get('photo_pos', '50% 50%')}/cover no-repeat;}}"
              f".body-area{{justify-content:{'flex-end' if side == '0deg' else 'flex-start'};}}.arc,.arc2{{display:none}}.idx,.kicker{{color:{THEMES[t]['fg']};text-shadow:0 1px 10px rgba(0,0,0,.55)}}</style>")
    return (f"<!DOCTYPE html><html lang='{CFG.get('lang', 'en')}'><head><meta charset='utf-8'>{head(t)}{ph}</head><body>"
            f"<div class='card {ty}'>{top(card, total)}"
            f"<div class='body-area'>{b}</div>{foot(card, t, cover=(ty=='cover'))}</div></body></html>")


# Shrink type until the content column fits inside its box. This is the guard that
# keeps long headlines from silently overflowing the slide.
AUTOFIT = """
() => {
  const area = document.querySelector('.body-area');
  const root = document.documentElement;
  let s = 1.0;
  const fits = () => area.scrollHeight <= area.clientHeight + 1;
  while (!fits() && s > 0.55) { s -= 0.02; root.style.setProperty('--s', s.toFixed(2)); }
  return s;
}
"""


def main():
    global CFG, THEMES, LOGO_DIR, FONT_DIR
    if len(sys.argv) < 3:
        print("usage: render_carousel.py card_script.json out_dir", file=sys.stderr)
        return 2

    try:
        CFG = brandcfg.load()
        LOGO_DIR = None if CFG["logo"].get("text") else brandcfg.logo_dir(CFG)
        FONT_DIR = brandcfg.font_dir(CFG)
    except brandcfg.BrandError as e:
        print(f"ERROR  {e}", file=sys.stderr)
        return 2
    THEMES = CFG["themes"]

    script = json.loads(pathlib.Path(sys.argv[1]).read_text())
    out = pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    slug = script["meta"]["slug"]
    cards = script["cards"]
    total = len(cards)

    unknown = {c.get("theme") for c in cards} - set(THEMES)
    if unknown:
        print(f"ERROR  themes not in brand.json: {sorted(unknown)}", file=sys.stderr)
        return 2

    from playwright.sync_api import sync_playwright
    pngs = []
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        for c in cards:
            pg.set_content(build(c, total), wait_until="load")
            pg.wait_for_timeout(120)
            s = pg.evaluate(AUTOFIT)
            if s < 1.0:
                print(f"  card {c['n']:02d} ({c['type']}): autofit scaled type to {s:.2f}")
            f = out / f"{slug}-{c['n']:02d}.png"
            pg.screenshot(path=str(f))
            pngs.append(f)
        br.close()

    import img2pdf
    pdf = out / f"{slug}-linkedin.pdf"
    layout = img2pdf.get_layout_fun((img2pdf.px_to_pt(W, 96), img2pdf.px_to_pt(H, 96)))
    pdf.write_bytes(img2pdf.convert([str(f) for f in pngs], layout_fun=layout))

    fam = CFG["type"].get("headline_family", CFG["type"].get("body_family"))
    print(f"\n{len(pngs)} PNGs  |  PDF {pdf.stat().st_size/1024:.0f} KB  |  headline face: {fam}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
