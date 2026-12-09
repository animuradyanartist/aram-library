# How Aram chooses the next post's look so that the same design never comes twice in a row.
# Input: the brand's package, the kind of post wanted, and the history of this brand's last posts. Output: layout + colourway + picture + side.
import json, random
LIB = json.load(open(__file__.rsplit('/', 1)[0] + '/layouts.json'))
COLOURWAYS = ['soft', 'strong', 'dark', 'light', 'bright']      # which role is the field; text and accent follow from brand_colours.py
RULES = dict(layout_gap=6, colour_gap=1, picture_gap=12, max_offers_in=(1, 4), max_carousels_in=(1, 5))
FALLBACK = {'news': ['service', 'photo-hero', 'team', 'statement'], 'service': ['news', 'photo-labels', 'team'], 'thanks': ['welcome', 'statement', 'reviews'], 'welcome': ['thanks', 'statement'],
            'hours': ['statement', 'free-slots'], 'quote': ['statement', 'values'], 'reviews': ['quote', 'thanks', 'statement'], 'about': ['values', 'team', 'statement'], 'team': ['about', 'statement'], 'contact': ['thanks', 'statement']}
def pick(package_id, kind, history, pictures, rng=random):
    pk = next(p for p in LIB['packages'] if p['id'] == package_id); recent = history[-RULES['layout_gap']:]
    if kind == 'offer' and sum(h['kind'] == 'offer' for h in history[-(RULES['max_offers_in'][1] - 1):]) >= RULES['max_offers_in'][0]: kind = 'statement'      # not two offers close together
    for k in [kind] + FALLBACK.get(kind, []) + ['statement']:
        pool = [l for l in pk['layouts'] if l['type'] == k]
        fresh = [l for l in pool if l['id'] not in {h['layout'] for h in recent}]
        if fresh: layout = min(fresh, key=lambda l: sum(h['layout'] == l['id'] for h in history)); break           # the least used of the unused
    else:                                                                                                         # nothing fresh: the single-post layout used longest ago
        singles = [l for l in pk['layouts'] if not l['type'].startswith('carousel')]
        layout = min(singles, key=lambda l: max([i for i, h in enumerate(history) if h['layout'] == l['id']] or [-1])); k = layout['type']
    last_col = [h['colour'] for h in history[-RULES['colour_gap']:]]; seen = {h['colour'] for h in history if h['layout'] == layout['id']}       # this layout never returns in a colour it already had
    free_cols = [c for c in COLOURWAYS if c not in last_col and c not in seen] or [c for c in COLOURWAYS if c not in last_col]
    colour = min(free_cols, key=lambda c: sum(h['colour'] == c for h in history[-10:]) + rng.random() * .5)
    used = {h['picture'] for h in history[-RULES['picture_gap']:]}; free = [p for p in pictures if p not in used] or pictures
    return dict(kind=k, layout=layout['id'], colour=colour, picture=rng.choice(free), side='right' if len(history) % 2 else 'left')
if __name__ == '__main__':
    rng = random.Random(7); hist = []; pics = ['delivery', 'gift', 'location', 'bell', 'card', 'calendar', 'clock', 'hello', 'thumbs-up', 'discount', 'phone-chat', 'heart', 'key', 'idea']
    plan = ['news', 'statement', 'service', 'offer', 'thanks', 'news', 'offer', 'hours', 'service', 'statement', 'news', 'reviews', 'service', 'offer', 'welcome', 'news']
    for want in plan:
        c = pick('pk-clean-line', want, hist, pics, rng); hist.append(c); print(f"{want:10s} -> {c['layout']:26s} {c['kind']:10s} field={c['colour']:7s} picture={c['picture']:11s} {c['side']}")
    same_layout = sum(hist[i]['layout'] == hist[i - 1]['layout'] for i in range(1, len(hist))); same_look = sum((hist[i]['layout'], hist[i]['colour']) == (hist[j]['layout'], hist[j]['colour']) for i in range(len(hist)) for j in range(i))
    print('same layout twice in a row:', same_layout, '| same layout+colour ever repeated:', same_look, '| pictures repeated within 12:', sum(hist[i]['picture'] in [h['picture'] for h in hist[max(0, i - 12):i]] for i in range(len(hist))))
