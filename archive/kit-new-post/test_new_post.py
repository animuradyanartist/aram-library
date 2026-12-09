"""Tests for Aram's "New post" (kit/new_post.py). The model is a fake; rendering is real.
Run: python -m unittest tests/test_new_post.py -v
"""
import glob, json, os, shutil, sys, threading, unittest
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, L + 'kit')
import aram_model, new_post
import quality_gate

def passing_review(n=1):
    return {'ok': True, 'seen_at': ['full','320'], 'first_seen': 'synthetic fixture', 'defects': [],
            'slides': [{'slide': i, 'scores': {k: {'score': 9, 'evidence': 'synthetic fixture'} for k in quality_gate.DIMENSIONS}, 'defects': []} for i in range(1,n+1)]}


HEADS = {'test-cafe': 'ՍԵՂԱՆԸ ՊԱՏՐԱՍՏ Է', 'test-studio': 'ՁԵՐ ՕՐՎԱ ԾԱՂԻԿՆԵՐԸ'}


def brand_of(text): return 'test-cafe' if 'BRAND: TEST CAFE' in text else 'test-studio'


class Fake:
    """Answers like the model would. `bad_checks` = how many phone checks report a defect first."""
    def __init__(self, bad_checks=0, fmt='picture', price=False): self.bad, self.fmt, self.price, self.seen, self.lock = bad_checks, fmt, price, [], threading.Lock()
    def __call__(self, purpose, system, text, images):
        with self.lock: self.seen.append((purpose, system, text, images))
        b = brand_of(text) if purpose != 'check' else None
        pid = {'test-cafe': 'res005', 'test-studio': 'wed001'}.get(b)
        if purpose == 'decide': return {'format': self.fmt, 'format_reason': 'r', 'topic': 't', 'topic_reason': 'r', 'photos': [pid]}
        if purpose in ('design', 'fix'):
            if 'Format: carousel' in text:
                cards = [{'type': 'cover', 'theme': 'field', 'kicker': 'ԹԵՍՏ', 'headline': HEADS[b], 'sub': 'Կարճ տող', 'photo': pid, 'text_at': 'bottom'},
                         {'type': 'statement', 'theme': 'paper', 'kicker': 'ՄԵԿ', 'headline': 'Երկրորդ էջ', 'body': 'Մի նախադասություն։'},
                         {'type': 'cta', 'theme': 'dark', 'headline': 'Գրեք մեզ', 'body': 'Instagram-ով։', 'cta': 'Գրել', 'cta_sub': ''}]
                return {'philosophy_md': 'p', 'decisions': {}, 'card_script': {'meta': {'angles': [{'hook': 'a'}, {'hook': 'b'}], 'angle': 'a', 'angle_reason': 'r'}, 'cards': cards, 'captions': {'instagram': 'c'}, 'alt_text': ['1', '2', '3']}}
            head = HEADS[b] + (' 5000 ֏' if self.price and purpose == 'design' else '')
            return {'philosophy_md': 'p', 'decisions': {}, 'caption': 'c', 'post': {'t': 'photo', 'photo': pid, 'pos': '50% 50%', 'tone': {'top': 0, 'bot': .6}, 'box': [76, 980, 900], 'size': 60, 'head': head}}
        if purpose == 'check':
            with self.lock:
                if self.bad > 0: self.bad -= 1; return {'ok': False, 'first_seen': 'x', 'defects': [{'element': 'headline', 'problem': 'low contrast', 'fix': 'darker tone'}]}
            return passing_review(len(images)//2)


class NewPost(unittest.TestCase):
    made = []
    def setUp(self):
        from unittest.mock import patch
        for p in (patch('workflow_gate.require_ready', return_value={'notes':'test fixture','images':[],'look':{}}), patch('workflow_gate.require_weekly_route')):
            p.start(); self.addCleanup(p.stop)
    def run_post(self, fake, brand='test-cafe', **kw):
        aram_model.set_fake(fake); log = new_post.new_post(brand, **kw); self.made.append((brand, log['run'])); return log
    @classmethod
    def tearDownClass(cls):
        aram_model.set_fake(None)
        for b, r in cls.made:
            B = L + f'brands/{b}/'
            shutil.rmtree(B + f'new/{r}', ignore_errors=True); shutil.rmtree(B + f'kit-new-{r}', ignore_errors=True)
            if os.path.exists(B + f'weeks/new-{r}.json'): os.remove(B + f'weeks/new-{r}.json')

    def test_catalog_registers_both_skills_and_files_exist(self):
        cat = json.load(open(L + 'skills/catalog.json'))['skills']
        self.assertEqual({s['id'] for s in cat}, {'canvas-design', 'carousel-skill'})
        for s in cat:
            self.assertTrue(os.path.exists(L + s['path'] + '/' + s['entry'])); self.assertTrue(os.path.exists(L + s['adapter'])); self.assertEqual(len(s['commit']), 40)
        self.assertEqual([s['id'] for s in new_post.catalog('picture')], ['canvas-design'])
        self.assertEqual([s['id'] for s in new_post.catalog('carousel')], ['canvas-design', 'carousel-skill'])
        self.assertTrue(glob.glob(L + 'skills/vendor/canvas-design/LICENSE*') and glob.glob(L + 'skills/vendor/carousel-skill/LICENSE*'))

    def test_button_only_aram_chooses_and_goes_on(self):
        fake = Fake(fmt='picture'); aram_model.set_fake(fake)
        log = new_post.handle_update({'brand': 'test-cafe', 'message': {'chat': {'id': 1}, 'text': '➕ Նոր փոստ'}}); self.made.append(('test-cafe', log['run']))
        self.assertEqual(log['steps'][0]['format_by'], 'aram'); self.assertEqual(log['status'], 'preview ready')
        self.assertTrue(os.path.exists(log['files'][0])); self.assertEqual([p for p, *_ in fake.seen], ['decide', 'design', 'check'])
        box = json.load(open(log['outbox'])); self.assertFalse(box['sent']); self.assertEqual(box['request']['method'], 'sendPhoto')
        self.assertIn('SKILL canvas-design', fake.seen[1][1]); self.assertNotIn('SKILL carousel-skill', fake.seen[1][1])

    def test_owner_choice_is_kept(self):
        log = self.run_post(Fake(fmt='picture'), fmt='carousel', lang='hy')
        self.assertEqual(log['format'], 'carousel'); self.assertEqual(log['steps'][0]['format_by'], 'owner'); self.assertEqual(len(log['files']), 3)
        self.assertEqual({s['id'] for s in log['skills']}, {'canvas-design', 'carousel-skill'})
        self.assertEqual(json.load(open(log['outbox']))['request']['method'], 'sendMediaGroup')

    def test_at_most_two_fixes_then_held(self):
        fake = Fake(bad_checks=9); log = self.run_post(fake)
        self.assertEqual(log['fixes'], 2); self.assertTrue(log['status'].startswith('held'))
        self.assertEqual([p for p, *_ in fake.seen].count('fix'), 2); self.assertEqual(json.load(open(log['outbox']))['request']['method'], 'sendMessage')

    def test_one_defect_is_fixed_and_sent(self):
        log = self.run_post(Fake(bad_checks=1)); self.assertEqual(log['fixes'], 1); self.assertEqual(log['status'], 'preview ready')

    def test_invented_price_never_reaches_the_picture(self):
        fake = Fake(price=True); log = self.run_post(fake)
        first = log['steps'][2]; self.assertFalse(first['rendered']); self.assertIn('not in the brand facts', first['defects'][0]['problem'])
        self.assertEqual(log['status'], 'preview ready'); self.assertNotIn('֏', log['headline'])

    def test_two_brands_at_once_stay_apart(self):
        fake = Fake(fmt='carousel'); aram_model.set_fake(fake); res = {}
        ts = [threading.Thread(target=lambda b=b: res.__setitem__(b, new_post.new_post(b))) for b in ('test-cafe', 'test-studio')]
        [t.start() for t in ts]; [t.join() for t in ts]
        for b, log in res.items():
            self.made.append((b, log['run'])); out = os.path.dirname(log['files'][0]) + '/'
            self.assertIn(f'brands/{b}/new/', out)
            cfg = json.load(open(out + 'carousel-brand.json')); own = json.load(open(L + f'brands/{b}/brand.json'))
            self.assertEqual(cfg['themes']['field']['bg'], own['flat']); self.assertEqual(cfg['brand']['name'], own['name'])
            script = json.load(open(out + 'card_script.json')); self.assertEqual(script['cards'][0]['headline'], HEADS[b]); self.assertIn(f'photos/{b}/own/', script['cards'][0]['photo_path'])
        for purpose, system, text, images in fake.seen:
            if purpose in ('design', 'fix'):
                other = 'TEST STUDIO' if brand_of(text) == 'test-cafe' else 'TEST CAFE'
                self.assertNotIn(other, text); self.assertTrue(all(f'photos/{brand_of(text)}/own/' in i for i in images))

    def test_a_photo_of_another_brand_is_refused(self):
        c = new_post.context('test-cafe')
        pngs, defects = new_post.render_picture(c, {'post': {'t': 'photo', 'photo': 'wed001', 'head': 'Ա'}}, 'x', 'post')
        self.assertIsNone(pngs); self.assertIn('not one of this brand', defects[0]['problem'])


if __name__ == '__main__': unittest.main()
