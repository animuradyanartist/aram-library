# Brand colours -> colour roles for the packages. This is the rule Aram follows; the same maths should live in Zarg's code.
# Input: the brand's three colours (primary, secondary, accent), as Aram already stores them.
# Output: five roles every layout is built from:
#   dark   - main text on light fields, and dark fields          light  - light fields, and text on dark/strong fields
#   soft   - quiet coloured field (a tint of the brand colour)   strong - the brand colour as a loud field or accent
#   bright - second accent: fields with dark text, numbers on dark     pop - the third brand colour, small accents only
# Every role pair a layout uses is forced to a readable contrast; if a brand colour cannot give it, its lightness moves, never its hue.
import colorsys
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def hx(c): return '#%02X%02X%02X' % tuple(max(0, min(255, round(v * 255))) for v in c)
def lum(h):
    f = lambda v: v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    r, g, b = (f(v) for v in rgb(h)); return .2126 * r + .7152 * g + .0722 * b
def contrast(a, b): la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + .05) / (lb + .05)
def hls(h): r, g, b = rgb(h); return colorsys.rgb_to_hls(r, g, b)
def from_hls(h, l, s): return hx(colorsys.hls_to_rgb(h, max(0, min(1, l)), max(0, min(1, s))))
def push(col, other, need, direction):
    """Move col's lightness (direction +1 lighter / -1 darker) until contrast with `other` reaches `need`."""
    h, l, s = hls(col); n = 0
    while contrast(col, other) < need and n < 60: l += .015 * direction; col = from_hls(h, l, s); n += 1
    return col
def roles(primary, secondary, accent):
    hp, lp, sp = hls(primary)
    dark = from_hls(hp, .15, min(sp, .5)) if sp > .08 else '#1F1F1F'
    light = from_hls(hp, .955, min(sp, .35)) if sp > .08 else '#F5F2EC'
    soft = from_hls(hp, .82, min(sp, .5)) if sp > .08 else '#DAD5CB'
    # the brand's primary colour is always the loud one; only if it is nearly black/neutral does the most vivid other colour take over
    vivid = lambda c: hls(c)[2] * (1 - abs(hls(c)[1] - .5))
    strong = primary if contrast(primary, dark) >= 1.5 else max((secondary, accent), key=vivid)
    rest = [c for c in (secondary, accent, primary) if c != strong]
    bright = max(rest[:2], key=lambda c: lum(c))            # the lighter of the remaining two reads best on dark
    pop = next(c for c in rest if c != bright)             # the third colour: small accents only
    strong = push(strong, light, 3.2, -1)            # light text on strong, strong text on light (large type)
    bright = push(bright, dark, 4.6, +1)             # dark text on bright, bright text on dark
    soft = push(soft, dark, 7.0, +1)                 # body text on soft
    if contrast(strong, soft) < 1.6: soft = from_hls(hls(soft)[0], min(.9, hls(soft)[1] + .06), hls(soft)[2] * .7)
    pop = push(pop, light, 3.0, -1) if lum(pop) > .6 else pop
    r = dict(dark=dark, light=light, soft=soft, strong=strong, bright=bright, pop=pop)
    r['_checks'] = {k: round(v, 2) for k, v in {'dark on light': contrast(dark, light), 'dark on soft': contrast(dark, soft), 'light on strong': contrast(light, strong), 'dark on bright': contrast(dark, bright), 'bright on dark': contrast(bright, dark), 'light on dark': contrast(light, dark)}.items()}
    return r
# How each package's own colours map to the roles (package colour -> role). Packs marked fixed keep their illustration colours.
MAPS = {
 'pk-clean-line':     {'#A9DCD9': 'soft', '#FF5A3C': 'strong', '#33235C': 'dark', '#F8F0E8': 'light', '#FFC86B': 'bright'},
 'pk-premium-frames': {'#0F2E2A': 'dark', '#B8F070': 'bright', '#A9C7A0': 'soft', '#F3EBDD': 'light', '#E4572E': 'pop', '#1F7A78': 'strong', '#6FA8DC': 'soft'},
}
if __name__ == '__main__':
    import json, sys
    print(json.dumps(roles(*sys.argv[1:4]), indent=1))
