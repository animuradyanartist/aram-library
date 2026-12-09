# Apply a brand to a whole package page (grid or carousel): fields, text, and every illustration inside it.
#   1. every inline SVG illustration is recoloured through its pack's palette table (recolour.py)
#   2. the package's own field colours are replaced by brand roles (FIELDS below)
#   3. any text that lost its contrast on its new field switches to the readable one of dark / light
#   4. pack D characters (PNG) are recoloured and written next to the page
import os, re, shutil
from brand_colours import contrast
import recolour
V = '/Users/animuradyan/project/Zarg-video/aram-library/variants/'
FIELDS = {
 'pk-clean-line':     ('hf-a', {'#A9DCD9': 'soft', '#FF5A3C': 'strong', '#33235C': 'dark', '#F8F0E8': 'light', '#FFC86B': 'bright'}),
 'pk-premium-frames': ('hf-b',   {'#0F2E2A': 'dark', '#B8F070': 'bright', '#A9C7A0': 'soft', '#F3EBDD': 'light', '#E4572E': 'pop', '#1F7A78': 'strong', '#6FA8DC': 'soft'}),
 'pk-playful':        ('hf-e', {'#027963': 'strong', '#FE5417': 'bright', '#FDAAB8': 'soft', '#FEA665': 'bright+', '#FBE9D5': 'light', '#0B9BDA': 'pop', '#111111': 'dark'}),
 'pk-earthy':         ('hf-c', {'#F6E9D8': 'soft+', '#9CAA80': 'strong', '#F8897A': 'bright', '#C54F3C': 'pop', '#6B4423': 'dark', '#FFFDF8': 'light'}),
 'pk-characters':     ('hf-d', {'#F08A6B': 'pop', '#E9B03A': 'bright', '#3F6FA8': 'strong', '#21343A': 'dark', '#F6EEE0': 'light'}),
}
HEX = r'#[0-9A-Fa-f]{6}'
def readable(fg, bg, R, accent=False):
    if contrast(fg, bg) >= (2.2 if accent else 3.0): return fg
    if accent:
        best = max((R['bright'], R['strong'], R['pop']), key=lambda c: contrast(c, bg))
        if contrast(best, bg) >= 2.4: return best
    return max((R['dark'], R['light']), key=lambda c: contrast(c, bg))
def apply(package, part, R, out, zoom=None):
    pack, fields = FIELDS[package]; src = V + package + '/' + part; shutil.rmtree(out, ignore_errors=True); shutil.copytree(src, out, ignore=shutil.ignore_patterns('sheet'))
    h = open(out + '/index.html').read(); keep = []
    if pack and pack != 'hf-d' and package != 'pk-clean-line':                      # 1. illustrations (clean line's drawings already use the field colours)
        def one(m):
            tag = m.group(0); o = re.search(r' data-o="([^"]*)"', tag)                 # pack B is embedded already recoloured: go back to its own colours first
            if o: tag = re.sub(r'(style="[^"]*?)--ink[^"]*"', lambda q: q.group(1) + o.group(1) + '"', tag, 1)
            keep.append(recolour.svg(tag, pack, R)); return f'§S{len(keep)-1}§'
        h = re.sub(r'<svg class="il"[^>]*>', one, h)
    for old, spec in fields.items(): h = re.sub(re.escape(old), '§' + spec + '§', h, flags=re.I)             # 2. fields
    for spec in set(fields.values()): h = h.replace('§' + spec + '§', recolour.target(spec, R))
    if package != 'pk-premium-frames':                                             # 3. text contrast, post by post
        head, *posts = re.split(r'(?=<div class="p v)', h); fixed = []
        for post in posts:
            m = re.match(r'<div class="p v\d"[^>]*style="[^"]*background:(' + HEX + ')', post); bg = m.group(1) if m else None
            def st(mm, bg=bg):
                s = mm.group(1); own = re.search(r'background:(' + HEX + ')', s); col = re.search(r'(?<![-a-z])color:(' + HEX + ')', s)
                if not col or not (own or bg): return mm.group(0)
                accent = 'font-size:' in s and int(re.search(r'font-size:(\d+)', s).group(1)) >= 200 and not own
                new = readable(col.group(1), own.group(1) if own else bg, R, accent)
                return 'style="' + s.replace('color:' + col.group(1), 'color:' + new, 1) + '"' if own or True else mm.group(0)
            def st_safe(mm):
                s = mm.group(1)
                if '--ink' in s or '--c1' in s or '--accent' in s: return mm.group(0)
                return st(mm)
            fixed.append(re.sub(r'style="([^"]*)"', st_safe, post))
        h = head + ''.join(fixed)
    for i, k in enumerate(keep): h = h.replace(f'§S{i}§', k)
    if zoom: h = re.sub(r'zoom:[0-9.]+;', f'zoom:{zoom};', h, count=1)
    open(out + '/index.html', 'w').write(h)
    if pack == 'hf-d':                                                              # 4. textured characters
        from PIL import Image
        for f in os.listdir(out):
            if f.endswith('.png'): recolour.png(Image.open(out + '/' + f), R).save(out + '/' + f)
    return out
if __name__ == '__main__':
    import sys
    from brand_colours import roles
    package, part, out = sys.argv[1:4]; apply(package, part, roles(*sys.argv[4:7]), out, zoom=.4 if part == 'grid' else .355)
