# Recolour any illustration of the library to a brand. Each pack has a palette table: source colour -> what it becomes.
# Targets are brand roles from brand_colours.py, optionally lighter (+) or darker (-), or "keep" (skin, white, paper stay as drawn).
#   SVG packs (A, B, C, E): every colour is its own layer with a CSS variable, so recolouring = rewriting the variables. Lossless.
#   Pack D (textured PNG): each pixel moves by the same offset as its nearest palette colour, with soft blending, so the grain survives.
import re, numpy as np
from brand_colours import rgb, hx, roles, contrast, push
PALETTES = {
 'hf-a': [('ink', 'dark'), ('accent', 'strong')],
 'hf-b': [('#FDC119', 'bright'), ('#0E85FD', 'strong'), ('#FC5F53', 'pop'), ('#0EC57E', 'strong-'), ('#55DDE2', 'soft'), ('#EFD7A2', 'bright+'), ('ink', 'dark')],
 'hf-c': [('#F88475', 'bright'), ('#FCE8CF', 'soft+'), ('#9CA87E', 'strong'), ('#C34D3A', 'pop'), ('#CD5845', 'pop'), ('#FCBD9E', 'keep'), ('#FDC5A6', 'keep'), ('#FDFCFB', 'keep'), ('#FCF7F2', 'keep'), ('ink', 'dark')],
 'hf-e': [('#FBEAD5', 'light'), ('#03755F', 'strong'), ('#0F9DD7', 'pop'), ('#FD5315', 'bright'), ('#FD5B1F', 'bright'), ('#FCA8B6', 'soft'), ('#FA879A', 'soft'), ('#F36B7C', 'soft'), ('#FCA469', 'bright+'), ('ink', 'dark')],
 'hf-d': [('#FBE9D2', 'light'), ('#EA9719', 'bright'), ('#F2B544', 'bright'), ('#294853', 'strong-'), ('#385F70', 'strong-'), ('#658189', 'strong'), ('#AAB9B6', 'soft'), ('#E8693F', 'keep'), ('#EA8156', 'keep'), ('#B55B2B', 'keep'),   # the warm coral family stays: cheeks and skin shadows share it, recolouring it stains faces
          ('#F7AE81', 'keep'), ('#F29B6B', 'keep'), ('#F4D5B4', 'keep'), ('#FFFFFF', 'keep'), ('#1E2A33', 'keep')],
}
def mix(a, b, t): return hx(tuple(x + (y - x) * t for x, y in zip(rgb(a), rgb(b))))
def target(spec, R, src=None):
    if spec == 'keep': return src
    base = R[spec.rstrip('+-')]
    if spec.endswith('+'): return mix(base, R['light'], .55)
    if spec.endswith('-'): return mix(base, R['dark'], .45)
    return base
def lab(c):
    c = np.asarray(c, float); c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    x, y, z = c @ np.array([.4124, .2126, .0193]) / .9505, c @ np.array([.3576, .7152, .1192]), c @ np.array([.1805, .0722, .9505]) / 1.089
    f = lambda t: np.where(t > .008856, np.cbrt(t), 7.787 * t + 16 / 116); fx, fy, fz = f(x), f(y), f(z)
    return np.stack([116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)], -1)
def nearest(colour, pack):
    pal = [(s, t) for s, t in PALETTES[pack] if s.startswith('#')]; d = np.linalg.norm(lab([rgb(s) for s, _ in pal]) - lab(rgb(colour)), axis=1)
    return pal[int(d.argmin())]
def svg(text, pack, R, accent='strong'):
    """Rewrite the colour variables of one library SVG for a brand. `accent` picks the role of pack A's single colour blob."""
    def one(m):
        out = []
        for part in m.group(1).split(';'):
            if ':' not in part: continue
            k, v = part.split(':', 1); k = k.strip(); v = v.strip()
            if k == '--ink': v = R['dark']
            elif k == '--accent': v = R[accent]
            elif k.startswith('--c') and v.startswith('#'):
                s, t = nearest(v, pack); v = target(t, R, v)
                if t != 'keep' and contrast(v, R['dark']) < 2.4: v = push(v, R['dark'], 2.6, +1)      # a fill may never swallow the line drawn on it
            out.append(f'{k}:{v}')
        return 'style="' + ';'.join(out) + '"'
    return re.sub(r'style="([^"]*--(?:ink|accent|c1)[^"]*)"', one, text, count=1)
def png(img, R, pack='hf-d', softness=9.0):
    """Recolour a textured character. img: PIL RGBA. Returns PIL RGBA."""
    from PIL import Image
    a = np.asarray(img.convert('RGBA')).astype(float); c = a[..., :3] / 255
    pal = PALETTES[pack]; src = np.array([rgb(s) for s, _ in pal]); dst = np.array([rgb(target(t, R, s)) for s, t in pal])
    d = np.linalg.norm(lab(c)[..., None, :] - lab(src)[None, None], axis=-1); w = np.exp(-(d - d.min(-1, keepdims=True)) / softness); w /= w.sum(-1, keepdims=True)
    out = c + (w[..., None] * (dst - src)[None, None]).sum(-2)
    return Image.fromarray(np.dstack([np.clip(out, 0, 1) * 255, a[..., 3]]).astype('uint8'), 'RGBA')
