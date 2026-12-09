# Shared colour groups: every package can be shown in every group. A group = the same six roles a brand gives (brand_colours.roles).
import os, re, sys, json, shutil
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, A + 'guide')
import apply_brand
from brand_colours import contrast
ROLES = ['dark', 'light', 'soft', 'strong', 'bright', 'pop']
# v2 (owner, 2026-11-28): the groups are the eight palettes she sent as references. Each has 2-5 given colours; the roles a palette
# does not cover are derived from its own colours (a darker or lighter step of the same hue), never a foreign colour. Derived ones are listed.
# v3 (owner, same day): group "Wasabi and cassis" removed; the orange of two groups replaced by her own swatch #EE8165;
# the two one-hue groups got a contrasting accent in the "bright" role, the one every package uses (apricot for the teal one, tomato for the green one); their given main colour is "strong".
GROUPS = [
 ('1 · Կապույտ և կորալ',     'տրված՝ 4, ստացված՝ 2',            ['#0A1F4D', '#FFE1D7', '#C9DBFD', '#0259DD', '#EE8165', '#84AFFB']),
 ('2 · Ծովածոց',             'տրված՝ 3, ստացված՝ 2, ավելացված՝ 1', ['#0F2A2A', '#D9FAF4', '#A6EDE0', '#00BFA6', '#FFB347', '#008F7D']),
 ('3 · Անտառ և լայմ',        'տրված՝ 3, ստացված՝ 2, ավելացված՝ 1', ['#16301F', '#EAF7E8', '#C5E6B0', '#7DC242', '#F2784B', '#3F8F2B']),
 ('4 · Ծովային և կորալ',     'տրված՝ 4, ստացված՝ 2',            ['#0B1F3A', '#F0F4F8', '#BFE6EA', '#0FA3B1', '#EE8165', '#087482']),
 ('5 · Սիրամարգ և վարդ',     'տրված՝ 3, ստացված՝ 3',            ['#0F4C5C', '#F4EBDD', '#E8DCB8', '#B5655D', '#E9A79F', '#7E3F39']),
 ('6 · Մատչա և ածուխ',       'տրված՝ 2, ստացված՝ 3',            ['#222222', '#F3F7F3', '#C2D8C4', '#5E8A64', '#C2D8C4', '#5E8A64']),
 ('7 · Վարդագույն և սապֆիր', 'տրված՝ 2, ստացված՝ 3',            ['#062045', '#FDF3F5', '#F2C4CE', '#1B4B9B', '#F2C4CE', '#D9728A']),
]
PICK = {'pk-premium-frames': [1, 3, 7], 'pk-clean-line': [0, 3, 5], 'pk-playful': [0, 4, 5], 'pk-earthy': [0, 3, 7], 'pk-characters': [0, 2, 5]}
NAMES = {'pk-premium-frames': 'Պրեմիում շրջանակներ', 'pk-clean-line': 'Մաքուր գիծ', 'pk-playful': 'Խաղային', 'pk-earthy': 'Հողագույն', 'pk-characters': 'Կերպարներով'}
def group(i): return dict(zip(ROLES, GROUPS[i][2]))
if __name__ == '__main__':
    OUT = A + 'guide/demo/groups/'; shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT); styles = {}; rows = ''
    for gi, (name, src, cols) in enumerate(GROUPS):
        R = group(gi); cells = ''
        for pk, idx in PICK.items():
            d = f'{OUT}g{gi + 1}/{pk}'; apply_brand.apply(pk, 'grid', R, d); h = open(d + '/index.html').read(); pre = f'g{gi + 1}/{pk}/'
            st = re.search(r'<style>(.*?)</style>', h, re.S).group(1); st = re.sub(r'html,body\{[^}]*\}main\{[^}]*\}', '', st)
            fam = {}                                                                     # fonts get a per-group name so the files resolve from the preview page
            def ff(m): fam[m.group(1)] = 1; return m.group(0).replace("url('", "url('" + pre)
            st = re.sub(r"@font-face\{font-family:'([^']+)';src:url\('(?!http)[^']+'\)[^}]*\}", ff, st)
            faces = ''.join(re.findall(r'@font-face\{[^}]*\}', st)); rules = re.sub(r'@font-face\{[^}]*\}', '', st)
            scoped = re.sub(r'([^{}]+)\{([^{}]*)\}', lambda m: ','.join(f'.g{gi + 1} ' + x.strip() for x in m.group(1).split(',')) + '{' + m.group(2) + '}', rules)   # colours set in the package CSS must stay inside their own group
            styles[(gi, pk)] = (faces if gi == 0 else '') + scoped
            fonts = ''.join(re.findall(r"@font-face\{[^}]*\}", st)) if gi == 0 else ''
            posts = re.split(r'(?=<div class="p v)', h[h.index('<main>'):h.index('</main>')])[1:]
            cells += ''.join('<div class="cell">' + re.sub(r'<img src="', '<img src="' + pre, posts[i]) + '</div>' for i in idx)
        sw = ''.join(f'<div style="background:{c};color:{R["dark"] if contrast(R["dark"], c) > contrast(R["light"], c) else R["light"]}"><b>{r}</b><span>{c}</span></div>' for r, c in zip(ROLES, cols))
        rows += f'<section><h2>{name}<small>{src}</small></h2><div class="row"><div class="swp">{sw}</div><div class="posts g{gi + 1}">{cells}</div></div></section>'
    head = ''.join(f'<span style="width:{3 * 230}px">{NAMES[pk]}</span>' for pk in PICK)
    css = ''.join(styles.values())
    page = ('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@400;600;700;800&family=Train+One&display=swap"><style>' + css +
            'html,body{margin:0;background:#1b1b1b;color:#fff;font-family:"Noto Sans Armenian",sans-serif}section{padding:22px 30px 6px}h2{margin:0 0 12px;font-size:32px;font-weight:800}h2 small{font-size:18px;font-weight:600;opacity:.6;margin-left:18px}'
            '.hd{display:flex;gap:0;padding:24px 30px 0 282px;font-size:22px;font-weight:700}.hd span{display:block}.row{display:flex;gap:22px;align-items:flex-start}.swp{flex:0 0 230px;border-radius:16px;overflow:hidden}.swp div{height:45px;display:flex;justify-content:space-between;align-items:center;padding:0 14px;font-size:16px}.swp span{font-family:monospace;font-size:14px}'
            '.posts{display:flex;gap:14px}.cell{flex:0 0 216px;width:216px;height:270px;overflow:hidden;border-radius:8px}.cell>.p{zoom:.2}</style><div class="hd">' + head + '</div>' + rows + '</html>')
    open(OUT + 'index.html', 'w').write(page); json.dump([dict(name=n, source=s, **dict(zip(ROLES, c))) for n, s, c in GROUPS], open(A + 'guide/colour_groups.json', 'w'), ensure_ascii=False, indent=1); print('ok')
