# Stock photo library for Aram: checks every file, writes index.json and one overview sheet per field.
# Run from aram-library/photos/stock:  ~/lemo-opuscar/.venv/bin/python build_index.py
import json, os
from PIL import Image, ImageDraw, ImageFont, ImageOps

FIELDS = {'education': 'Կրթություն', 'restaurant': 'Ռեստորան և սրճարան', 'wedding': 'Հարսանիք', 'interior': 'Ինտերիերի դիզայն'}
C, CW, CH = 10, 216, 270          # overview cell is 4:5, the same shape as a post
font = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 20)
index, bad = {}, []
os.makedirs('overview', exist_ok=True)
for n, hy in FIELDS.items():
    meta = json.load(open(f'{n}/credits.json', encoding='utf8'))
    rows = (len(meta) + C - 1) // C
    sheet = Image.new('RGB', (C * CW, rows * CH), (18, 18, 18)); d = ImageDraw.Draw(sheet)
    for k, m in enumerate(meta):
        p = f"{n}/{m['file']}"
        try:
            im = Image.open(p); im.load(); im = im.convert('RGB')
        except Exception:
            bad.append(p); continue
        m['w'], m['h'] = im.size
        m['shape'] = 'portrait' if im.height > im.width * 1.1 else 'landscape' if im.width > im.height * 1.1 else 'square'
        m['full_post_ok'] = im.height >= 1350 and im.width >= 1080      # big enough to fill a 1080x1350 post without enlarging
        m['source'] = 'https://unsplash.com/photos/' + m['unsplash_id'].replace('photo-', '')
        t = ImageOps.fit(im, (CW - 4, CH - 4), Image.LANCZOS)
        x, y = (k % C) * CW + 2, (k // C) * CH + 2
        sheet.paste(t, (x, y)); d.rectangle([x, y, x + 62, y + 24], fill=(255, 230, 0)); d.text((x + 4, y + 2), m['file'][:6], fill=(0, 0, 0), font=font)
    sheet.save(f'overview/{n}.jpg', quality=84)
    json.dump(meta, open(f'{n}/credits.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    index[n] = dict(name_hy=hy, count=len(meta), photos=meta)
    print(n, len(meta), 'portrait', sum(m.get('shape') == 'portrait' for m in meta), 'fills a post', sum(bool(m.get('full_post_ok')) for m in meta))
json.dump(dict(licence='Unsplash License (free to use, also commercially; no permission or credit required)', collected='2026-12-01', fields=index),
          open('index.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('BAD', bad)
