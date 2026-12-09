"""The onboarding gate (kit/gate.py), the one quality system (kit/quality.py) and the renderer's debug marker.
Run: python3 -m unittest discover tests
"""
import json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, L + 'kit')
import gate, quality, brand as brand_ctx


class RealBrands(unittest.TestCase):
    def test_ket_is_ready_for_its_look_test_but_not_production(self):
        rep, _ = gate.report(L, 'ket')
        self.assertEqual([ok for _, ok, _ in rep], [True] * 5 + [False])
        self.assertTrue(gate.require(L, 'ket', 'look-test')['images'])          # the reference images reach the specialists
        with self.assertRaisesRegex(gate.WorkflowBlocked, 'HELD at O6'): gate.require(L, 'ket', 'production')
        with self.assertRaises(gate.WorkflowBlocked): brand_ctx.context('ket')

    def test_brands_without_evidence_are_held_at_o1(self):
        for b in ('gotravel', 'nish', 'rs-wedding'):
            with self.assertRaisesRegex(gate.WorkflowBlocked, 'HELD at O1'): gate.require(L, b, 'look-test')

    def test_unknown_and_odd_names(self):
        with self.assertRaises(gate.WorkflowBlocked): brand_ctx.context('no-such-brand')
        self.assertFalse(any(ok for _, ok, _ in gate.report(L, '../ket')[0]))


class Synthetic(unittest.TestCase):
    """A copy of Ket's evidence in a temporary repo, broken one rule at a time."""
    def setUp(self):
        self.root = Path(tempfile.mkdtemp()); r = self.root
        for rel in ('brands/ket', 'photos/ket/own', 'docs/plans/ket-yoga-research.md', 'docs/plans/ket-yoga-plan.md', 'skills/ket-yoga/SKILL.md'):
            src, dst = Path(L) / rel, r / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            (shutil.copytree(src, dst, ignore=shutil.ignore_patterns('flow', 'kit-*', 'week-*', 'weeks', 'dec*')) if src.is_dir() else shutil.copy(src, dst))
        self.d = json.loads((r / 'brands/ket/onboarding.json').read_text())
    def tearDown(self): shutil.rmtree(self.root, ignore_errors=True)
    def write(self): (self.root / 'brands/ket/onboarding.json').write_text(json.dumps(self.d))
    def first_failure(self):
        self.write(); return next((s, why) for s, ok, why in gate.report(self.root, 'ket')[0] if not ok)

    def test_copy_passes_like_the_original(self):
        self.assertEqual(self.first_failure()[0], 'O6 look approval')

    def test_too_few_posts_read(self):
        self.d['research']['own_posts'] = self.d['research']['own_posts'][:22]
        self.assertEqual(self.first_failure()[0], 'O1 research')

    def test_one_pinterest_search_is_not_enough(self):
        self.d['references']['queries'] = ['travel agency instagram']
        s, why = self.first_failure(); self.assertEqual(s, 'O4 references'); self.assertIn('queries', why)

    def test_a_reference_without_its_image(self):
        self.d['references']['items'][0]['files'] = ['brands/ket/refs/deep/missing.png']
        self.assertEqual(self.first_failure()[0], 'O4 references')

    def test_stock_photos_need_the_owners_yes(self):
        (self.root / 'photos/stock/travel').mkdir(parents=True)
        self.d['photos']['folder'] = 'photos/stock/travel'
        s, why = self.first_failure(); self.assertEqual(s, 'O3 photos'); self.assertIn('stock_approval', why)

    def test_a_package_look_is_not_an_identity(self):
        self.d['look']['source'] = 'package 6 Editorial'
        self.assertEqual(self.first_failure()[0], 'O5 identity')

    def test_another_brands_font_and_colour(self):
        other = self.root / 'brands/nish'; other.mkdir(parents=True)
        cfg = json.loads((self.root / 'brands/ket/brand.json').read_text())
        (other / 'brand.json').write_text(json.dumps(cfg))                  # Nish recoloured into Ket's exact look
        self.assertEqual(self.first_failure()[0], 'O5 identity')

    def test_approval_written_by_hand_without_the_owners_words(self):
        self.d['approval'] = {'status': 'approved', 'by': 'Claude', 'at': '2026-12-09', 'verdict': 'looks good'}
        s, why = self.first_failure(); self.assertEqual(s, 'O6 look approval')


class Quality(unittest.TestCase):
    def test_every_dimension_is_scored_for_every_format(self):
        for fmt in ('picture', 'carousel', 'simple'):
            dims = {d for v in quality.roles_for(fmt).values() for d in v}
            self.assertEqual(dims, set(quality.DIMENSIONS))
        self.assertLessEqual(len(quality.roles_for('picture')), 3)   # owner, 9 Dec 2026: at most three reviewers; self.assertEqual(set(quality.roles_for('simple')), {'facts', 'art'})

    def _scores(self, low=None):
        s = {1: {d: [(9, 'seen')] for d in quality.DIMENSIONS}}
        if low: s[1][low[0]] = [(low[1], 'seen')]
        return s

    def test_thresholds(self):
        self.assertEqual(quality.threshold_defects(self._scores(), 1), [])
        self.assertTrue(quality.threshold_defects(self._scores(('concept', 8)), 1))       # critical below 9
        self.assertTrue(quality.threshold_defects(self._scores(('craft', 7)), 1))         # below 8
        s = {1: {d: [(8, 'seen')] for d in quality.DIMENSIONS}}
        for d in quality.CRITICAL: s[1][d] = [(9, 'seen')]
        self.assertTrue(quality.threshold_defects(s, 1))                                  # mean 8.44 < 9

    def test_a_score_without_evidence_does_not_count(self):
        rv = {'ok': True, 'seen_at': ['full', '320'], 'first_seen': 'x', 'defects': [], 'slides': [{'slide': 1, 'defects': [], 'scores': {'hook': {'score': 10, 'evidence': ''}}}]}
        issues, scores = quality.review_defects(rv, 1, ('hook',), 'feed')
        self.assertTrue(issues); self.assertEqual(scores, {})

    def test_independence(self):
        self.assertTrue(quality.independent(['cli', 'api', 'handoff']))
        self.assertFalse(quality.independent(['cli', 'fake'])); self.assertFalse(quality.independent([]))


class Renderer(unittest.TestCase):
    def test_make_by_hand_is_a_debug_render(self):
        if not shutil.which('node'): self.skipTest('node not installed')
        wk = 'trial-gatetest'; B = Path(L) / 'brands/test-cafe'
        (B / 'weeks').mkdir(exist_ok=True)
        (B / f'weeks/{wk}.json').write_text(json.dumps({'posts': [{'name': 'p1', 't': 'flat', 'size': 70, 'head': 'Փորձ'}]}))
        try:
            env = {k: v for k, v in os.environ.items() if k != 'ARAM_STAGE'}
            r = subprocess.run([sys.executable, L + 'kit/make.py', 'test-cafe', wk, '--again'], capture_output=True, text=True, env=env, cwd=L)
            self.assertIn('NOT FOR DELIVERY', r.stdout)
            self.assertTrue((B / f'kit-{wk}/NOT-FOR-DELIVERY.txt').exists())
            from PIL import Image
            self.assertEqual(Image.open(B / f'kit-{wk}/small/p1.jpg').width, 320)
            self.assertIn('ART DIRECTOR', (B / f'kit-{wk}/judges.md').read_text())
        finally:
            os.remove(B / f'weeks/{wk}.json'); shutil.rmtree(B / f'kit-{wk}', ignore_errors=True)


class FewerPosts(unittest.TestCase):
    """An account with fewer than 40 posts passes O1 only with every post read AND the owner's recorded yes."""
    def test_rule(self):
        base = {'report': 'docs/plans/mygift-research.md', 'read_at': '2026-12-09', 'by': 'test', 'profile_post_count': 29,
                'profile_post_count_seen': 'header', 'competitors': [f'https://www.instagram.com/c{i}/' for i in range(8)]}
        posts = [f'https://www.instagram.com/p/x{i}/' for i in range(29)]
        ok = {'by': 'owner', 'at': '2026-12-09', 'words': 'yes'}
        run = lambda r: gate._o1(Path(L), Path(L) / 'brands/mygift', {'research': r}, {})
        run(dict(base, own_posts=posts, fewer_posts_approval=ok))
        with self.assertRaises(ValueError): run(dict(base, own_posts=posts))                                   # no owner yes
        with self.assertRaises(ValueError): run(dict(base, own_posts=posts[:28], fewer_posts_approval=ok))     # not every post
        with self.assertRaises(ValueError): run(dict(base, own_posts=posts, fewer_posts_approval=dict(ok, by='designer')))
        with self.assertRaises(ValueError): run(dict(base, own_posts=posts, profile_post_count=45, fewer_posts_approval=ok))


class Precheck(unittest.TestCase):
    """The two pre-review mistakes of the 9 Dec acceptance runs are caught before a fix is spent."""
    def run_pre(self, posts, caption=''):
        if not shutil.which('node'): self.skipTest('node not installed')
        f = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8')
        json.dump({'posts': posts, 'caption': caption}, f, ensure_ascii=False); f.close()
        name = 'precheck-' + os.path.basename(f.name)[:-5]
        try:
            r = subprocess.run([sys.executable, L + 'kit/aram_flow.py', 'precheck', 'ket', f.name], capture_output=True, text=True, cwd=L)
            return json.loads(r.stdout)
        finally:
            os.remove(f.name); shutil.rmtree(L + f'brands/ket/kit-{name}', ignore_errors=True)
            if os.path.exists(L + f'brands/ket/weeks/{name}.json'): os.remove(L + f'brands/ket/weeks/{name}.json')

    def test_rewritten_phone_and_tiny_line_are_caught(self):
        head = {'role': 'head', 'text': 'Փորձ', 'box': [76, 200, 928], 'size': 70, 'align': 'center', 'ink': '#ffffff'}
        bad = self.run_pre([{'name': 'p1', 't': 'photo', 'photo': 'k02', 'head': 'Փորձ', 'ref': {'file': '01-invite-salty-prana.png', 'takes': 'centred serif low on the calm floor'}, 'type_blocks': [head, {'role': 'label', 'text': '093 228732', 'box': [76, 1200, 928], 'size': 21, 'align': 'center', 'ink': '#ffffff'}]}])
        text = ' '.join(bad['problems'])
        self.assertIn('093', text); self.assertIn('renderer failed', text)
        ok = self.run_pre([{'name': 'p1', 't': 'photo', 'photo': 'k02', 'head': 'Փորձ', 'ref': {'file': '01-invite-salty-prana.png', 'takes': 'centred serif low on the calm floor'}, 'type_blocks': [head, {'role': 'label', 'text': '+374 93 228732', 'box': [76, 1200, 928], 'size': 22, 'align': 'center', 'ink': '#ffffff'}]}])
        self.assertEqual(ok['problems'], [])
        self.assertTrue(any('not in the brand' in x for x in self.run_pre([{'name': 'p1', 't': 'photo', 'photo': 'stock-x', 'head': 'Փորձ'}])['problems']))

    def test_brand_colours_and_a_named_reference_are_required(self):
        # owner, 9 Dec 2026: «the main focus must be the brand colours and the references; make it very strict»
        head = {'role': 'head', 'text': 'Փորձ', 'box': [76, 200, 928], 'size': 70, 'align': 'center', 'ink': '#ffffff'}
        no_ref = ' '.join(self.run_pre([{'name': 'p1', 't': 'photo', 'photo': 'k02', 'head': 'Փորձ', 'type_blocks': [head]}])['problems'])
        self.assertIn('no saved reference', no_ref)
        vague = ' '.join(self.run_pre([{'name': 'p1', 't': 'photo', 'photo': 'k02', 'head': 'Փորձ', 'ref': {'file': '01-invite-salty-prana.png', 'takes': 'flat'}, 'type_blocks': [head]}])['problems'])
        self.assertIn('no saved reference', vague)
        off = ' '.join(self.run_pre([{'name': 'p1', 't': 'photo', 'photo': 'k02', 'head': 'Փորձ', 'ref': {'file': '01-invite-salty-prana.png', 'takes': 'centred serif low on the calm floor'}, 'type_blocks': [dict(head, ink='#C0FFEE')]}])['problems'])
        self.assertIn('#C0FFEE', off); self.assertIn('not the brand colours', off)



class AcceptHeldLook(unittest.TestCase):
    """A held look test is accepted only with --accept-held (the owner saw it under the bar), and that is recorded."""
    def test_held_needs_explicit_flag(self):
        import aram_flow as F
        tmp = tempfile.mkdtemp(); old = (F.STATE_ROOT, F.L)
        try:
            F.STATE_ROOT = F.L = tmp + '/'
            os.makedirs(tmp + '/brands/x/flow/w'); json.dump({'level': 'look-test', 'log': [], 'builds': {'p1': {'status': 'held: defects left after the allowed fixes', 'files': ['a.png'], 'reviews': []}}},
                                                           open(tmp + '/brands/x/flow/w/state.json', 'w'))
            json.dump({}, open(tmp + '/brands/x/onboarding.json', 'w')); open(tmp + '/w.txt', 'w').write('Approve the look')
            F.STATE_ROOT = tmp + '/brands/'
            with self.assertRaises(gate.WorkflowBlocked): F.approve_look('x', 'w', tmp + '/w.txt', 'approved')
            try: F.approve_look('x', 'w', tmp + '/w.txt', 'approved', accept_held=True)
            except Exception: pass   # the onboarding re-check of a synthetic brand may fail after the record is written
            d = json.load(open(tmp + '/brands/x/onboarding.json'))
            self.assertTrue(d['approval']['accepted_held']); self.assertEqual(d['approval']['by'], 'owner')
        finally:
            F.STATE_ROOT, F.L = old; shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__': unittest.main()
