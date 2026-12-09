# Seven shared colour groups (owner, 2026-11-28): every package can be shown in every group.
# Groups 1-5 are the five styles' own colours read as roles; 6-7 are new. A group = the same six roles a brand gives (brand_colours.roles).
import os, re, sys, json, shutil
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, A + 'guide')
import apply_brand
from brand_colours import contrast
ROLES = ['dark', 'light', 'soft', 'strong', 'bright', 'pop']
GROUPS = [
 ('1 · Անտառ և լայմ',        'Պրեմիում շրջանակների գույները', ['#0F2E2A', '#F3EBDD', '#A9C7A0', '#1F7A78', '#B8F070', '#E4572E']),
 ('2 · Անանուխ և կորալ',     'Մաքուր գծի գույները',           ['#33235C', '#F8F0E8', '#A9DCD9', '#FF5A3C', '#FFC86B', '#2BB6A3']),
 ('3 · Հողագույն',           'Հողագույնի գույները',           ['#6B4423', '#FFFDF8', '#EBD2B0', '#9CAA80', '#F8897A', '#C54F3C']),
 ('4 · Մանանեխ և ջինս',      'Կերպարներովի գույները',         ['#21343A', '#F6EEE0', '#BFD3E6', '#3F6FA8', '#E9B03A', '#F08A6B']),
 ('5 · Վառ խաղային',         'Խաղայինի գույները',             ['#111111', '#FBE9D5', '#FDAAB8', '#027963', '#FE5417', '#0B9BDA']),
 ('6 · Հատապտուղ և անանուխ', 'նոր',                           ['#1A1423', '#FFF6EA', '#C9F2D8', '#5B2A86', '#FF4F79', '#149C90']),
 ('7 · Օվկիանոս',            'նոր',                           ['#0B132B', '#F7FFF7', '#BDE0FE', '#05668D', '#FF6B35', '#00A896']),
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
            st = re.sub(r"@font-face\{font-family:'([^']+)';src:url\('(?!http)[^']+'\)[^}]*\}", ff, st); styles[pk] = st if pk not in styles else styles[pk]
            fonts = ''.join(re.findall(r"@font-face\{[^}]*\}", st)) if gi == 0 else ''
            posts = re.split(r'(?=<div class="p v)', h[h.index('<main>'):h.index('</main>')])[1:]
            cells += ''.join('<div class="cell">' + re.sub(r'<img src="', '<img src="' + pre, posts[i]) + '</div>' for i in idx)
        sw = ''.join(f'<div style="background:{c};color:{R["dark"] if contrast(R["dark"], c) > contrast(R["light"], c) else R["light"]}"><b>{r}</b><span>{c}</span></div>' for r, c in zip(ROLES, cols))
        rows += f'<section><h2>{name}<small>{src}</small></h2><div class="row"><div class="swp">{sw}</div><div class="posts">{cells}</div></div></section>'
    head = ''.join(f'<span style="width:{3 * 230}px">{NAMES[pk]}</span>' for pk in PICK)
    css = ''.join(styles.values())
    page = ('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@400;600;700;800&family=Train+One&display=swap"><style>' + css +
            'html,body{margin:0;background:#1b1b1b;color:#fff;font-family:"Noto Sans Armenian",sans-serif}section{padding:22px 30px 6px}h2{margin:0 0 12px;font-size:32px;font-weight:800}h2 small{font-size:18px;font-weight:600;opacity:.6;margin-left:18px}'
            '.hd{display:flex;gap:0;padding:24px 30px 0 282px;font-size:22px;font-weight:700}.hd span{display:block}.row{display:flex;gap:22px;align-items:flex-start}.swp{flex:0 0 230px;border-radius:16px;overflow:hidden}.swp div{height:45px;display:flex;justify-content:space-between;align-items:center;padding:0 14px;font-size:16px}.swp span{font-family:monospace;font-size:14px}'
            '.posts{display:flex;gap:14px}.cell{flex:0 0 216px;width:216px;height:270px;overflow:hidden;border-radius:8px}.cell>.p{zoom:.2}</style><div class="hd">' + head + '</div>' + rows + '</html>')
    open(OUT + 'index.html', 'w').write(page); json.dump([dict(name=n, source=s, **dict(zip(ROLES, c))) for n, s, c in GROUPS], open(A + 'guide/colour_groups.json', 'w'), ensure_ascii=False, indent=1); print('ok')
