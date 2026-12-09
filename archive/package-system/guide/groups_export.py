# Cut every colour version of a finished package into single posts and make overview sheets.
import os, sys, json
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, A + 'guide')
from colour_groups import GROUPS
KINDS = {'pk-premium-frames': (7, 6, 7), 'pk-playful': (7, 7, 6), 'pk-clean-line': (7, 7, 6), 'pk-earthy': (7, 7, 6), 'pk-characters': (7, 7, 6)}; NAMES = {'pk-premium-frames': 'Պրեմիում շրջանակներ', 'pk-playful': 'Խաղային', 'pk-clean-line': 'Մաքուր գիծ'}
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', 40) if os.path.exists('/System/Library/Fonts/Supplemental/Arial Unicode.ttf') else ImageFont.load_default()
for pk, counts in KINDS.items():
    kinds = [k for k, n in zip(('photo', 'illustration', 'simple'), counts) for _ in range(n)]; w, h, top = 270, 338, 70; allg = Image.new('RGB', (20 * w, len(GROUPS) * (h + top)), '#1b1b1b'); d = ImageDraw.Draw(allg)
    for gi, (name, _, cols) in enumerate(GROUPS):
        P = f'{A}groups/g{gi + 1}/{pk}/'; g = Image.open(P + 'set/sheet/t_0.jpg'); os.makedirs(P + 'posts', exist_ok=True); n = dict(photo=0, illustration=0, simple=0)
        for i, k in enumerate(kinds):
            r, c = divmod(i, 5); n[k] += 1; cell = g.crop((c * 1080, r * 1350, (c + 1) * 1080, (r + 1) * 1350)); cell.save(P + 'posts/%02d-%s-%d.jpg' % (i + 1, k, n[k]), quality=92)
            allg.paste(cell.resize((w, h), Image.LANCZOS), (i * w, gi * (h + top) + top))
        g.resize((2700, 2700)).save(P + 'set.jpg', quality=86); d.text((14, gi * (h + top) + 12), name, font=font, fill='#FFFFFF')
        for j, c in enumerate(cols): d.rectangle((900 + j * 70, gi * (h + top) + 14, 960 + j * 70, gi * (h + top) + 56), fill=c)
    allg.save(f'{A}groups/{pk}-all-groups.jpg', quality=86); print(pk, allg.size)
