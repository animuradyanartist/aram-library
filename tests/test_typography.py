"""Typography: the font registry (kit/fonts.py), the checks and the gate conditions (kit/typography.py), and the renderer's
proof in the browser that the requested face drew every letter (kit/make.py + kit/shot.mjs + kit/fontcheck.mjs).
Run: python3 -m unittest discover tests     (registry-building tests need fonttools + brotli; render tests need node)
"""
import importlib.util, json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, L + 'kit')
import fonts, gate, typography

HAS_FT = importlib.util.find_spec('fontTools') is not None and importlib.util.find_spec('brotli') is not None
HAS_NODE = shutil.which('node') is not None and os.path.isdir(fonts.node_cwd() + '/node_modules/playwright-core')


class Registry(unittest.TestCase):
    """The audit of the owner's library, as committed in fonts/registry.json."""
    @classmethod
    def setUpClass(cls): cls.reg = typography.registry(); cls.f = cls.reg['faces']

    def test_registry_is_current(self):
        self.assertEqual(self.reg['signature'], fonts.signature(), 'fonts/ changed: run python3 kit/fonts.py build')

    def test_every_font_file_is_audited(self):
        listed = {x['path'] for f in self.f.values() for x in f['files']}
        self.assertEqual(listed, {os.path.relpath(p, L) for p in fonts.font_files()})

    def test_known_gaps_of_the_library(self):
        arm = lambda fid: self.f[fid]['coverage']['armenian']
        self.assertIn('՞', arm('bebas')['missing_marks'])                     # the owner's rule: Bebas Armenian has no «՞»
        for fid in ('garun', 'zaritap'): self.assertTrue(set('՞՜՝։') <= set(arm(fid)['missing_marks']))
        self.assertFalse(arm('artsakh')['ev_ligature'])                       # Artsakh has no «և»
        for fid in ('noto-serif-armenian', 'noto-sans-armenian'):
            self.assertEqual(arm(fid)['level'], 'full'); self.assertEqual(arm(fid)['missing_marks'], [])
        self.assertTrue(self.f['bebas']['caps_only']); self.assertFalse(self.f['bahamas']['caps_only'])

    def test_duplicates_are_one_face(self):
        self.assertIn(sorted(['fonts/bebas.ttf', "fonts/arm-hmks-bebas-neue/Arm Hmk's Bebas Neue.TTF"]), [sorted(d) for d in self.f['bebas']['duplicates']])
        self.assertEqual(len(self.f['artsakh']['files']), 3)                  # artsakh.ttf, TTF/ and OTF/
        self.assertEqual([r['path'] for r in self.f['bebas']['render']], ['fonts/bebas.ttf'])
        self.assertEqual(len(self.f['noto-serif-armenian']['render']), 3)     # the three subset files, each with its unicode-range

    def test_licences(self):
        self.assertFalse(self.f['coronet']['production'])                    # AGENTS.md: samples only
        self.assertEqual(self.f['noto-serif-armenian']['licence']['status'], 'open')
        self.assertTrue(all(f['licence']['status'] in ('open', 'owner-library', 'samples-only', 'client-licensed', 'unknown') for f in self.f.values()))

    def test_specimens_exist_and_owner_leading_is_recorded(self):
        for fid, f in self.f.items(): self.assertTrue(f['specimen'] and os.path.exists(L + f['specimen']), fid)
        lh = {k: self.f[k]['typesetting']['line_height']['value'] for k in ('bebas', 'artsakh', 'bahamas', 'olive')}
        self.assertEqual(lh, {'bebas': 1.0, 'artsakh': 1.05, 'bahamas': 1.10, 'olive': 1.16})


@unittest.skipUnless(HAS_FT, 'fonttools and brotli not installed')
class DropIn(unittest.TestCase):
    """A new font in fonts/ is picked up with no engine change; without a licence note it is not for production."""
    def setUp(self):
        self.root = Path(tempfile.mkdtemp()); (self.root / 'fonts/client').mkdir(parents=True)
        shutil.copy(L + 'fonts/zaritap.ttf', self.root / 'fonts/client/NewFace.ttf')
        shutil.copy(L + 'fonts/library.json', self.root / 'fonts/library.json')
    def tearDown(self): shutil.rmtree(self.root, ignore_errors=True)

    def test_new_file_is_found_by_its_own_name(self):
        reg = fonts.build_registry(str(self.root) + '/', write=False)
        f = reg['faces']['zaritap']                                           # identified by its own name table, not by file name
        self.assertEqual(f['files'][0]['path'], 'fonts/client/NewFace.ttf')
        self.assertEqual(f['licence']['status'], 'owner-library')             # the library note covers this family

    def test_client_font_with_licence_note(self):
        lib = json.loads((self.root / 'fonts/library.json').read_text()); del lib['faces']['zaritap']
        (self.root / 'fonts/library.json').write_text(json.dumps(lib))
        reg = fonts.build_registry(str(self.root) + '/', write=False)
        fid = 'armeniapedia-zaritap'
        self.assertEqual(reg['faces'][fid]['licence']['status'], 'unknown'); self.assertFalse(reg['faces'][fid]['production'])
        (self.root / 'fonts/client/NewFace.ttf.licence.json').write_text(json.dumps({'status': 'client-licensed', 'brands': ['acme'], 'evidence': 'brands/acme/fonts/licence.pdf', 'holder': 'Acme LLC'}))
        reg = fonts.build_registry(str(self.root) + '/', write=False)
        self.assertTrue(typography.licence_ok(fid, 'acme', reg)[0]); self.assertFalse(typography.licence_ok(fid, 'other', reg)[0])


class Armenian(unittest.TestCase):
    def codes(self, t): return [c for c, _ in typography.armenian_problems(t)]

    def test_correct_text_passes(self):
        for t in ('Ինչո՞ւ հենց հիմա։', 'ԵՐԵՎԱՆ ԵՎ ԳՅՈՒՄՐԻ', 'Բարև՝ ընկեր', 'Ժամը 10:00-ին', 'SALE 2026', 'Գնե՛ք հիմա', '3D-ով', 'Telegram-ում՝'):
            self.assertEqual(self.codes(t), [], t)

    def test_errors(self):
        self.assertIn('ARM-ԵՒ', self.codes('ԵՐԵՒԱՆ'))
        self.assertIn('ARM-CAPS-և', self.codes('ԵՐևԱՆ'))
        self.assertIn('ARM-MIXED', self.codes('Երևan'))                       # a Latin look-alike inside an Armenian word
        self.assertIn('ARM-QUESTION', self.codes('Ինչու?'))
        self.assertIn('ARM-FULLSTOP', self.codes('Սպասում ենք:'))
        self.assertIn('ARM-MARK', self.codes('Ինչու ՞'))
        self.assertIn('ARM-SPACE', self.codes('Բարև ։'))


class Checks(unittest.TestCase):
    def flags(self, b, head): return typography.check_posts([{'name': 'p', 't': 'flat', 'head': head}], b)

    def test_missing_glyph_before_rendering(self):
        f = self.flags({'head_face': 'bebas'}, 'ԻՆՉՈ՞Ւ')
        self.assertTrue(any('MISSING-GLYPH «՞»' in x for x in f))
        self.assertTrue(any('MISSING-GLYPH' in x for x in self.flags({'head_face': 'zaritap'}, 'ԳԻՆԸ 12 000')))   # Zaritap has no digits

    def test_latin_partner_covers_latin(self):
        self.assertEqual(self.flags({'head_face': 'olive'}, 'ՍԵՂԱՆ SALE 2026'), [])          # Olive → Train One for Latin
        self.assertEqual(self.flags({'head_font': 'display', 'head_file': 'fonts/bahamas.ttf', 'head_latin': 'Squada One'}, 'Բուդապեշտ BUD'), [])
        self.assertTrue(any('MISSING-GLYPH «՜»' in x for x in self.flags({'head_face': 'artsakh', 'head_latin_face': 'squada-one'}, 'ՎԱ՜Յ')))   # «՜» in neither

    def test_unknown_face_fails_loudly(self):
        with self.assertRaises(typography.TypographyError): typography.roles({'head_face': 'no-such-face'})

    def test_brief_names_the_gaps(self):
        t = typography.brief({'head_face': 'bebas'})
        self.assertIn('bebas', t); self.assertIn('՞', t)


class Gate(unittest.TestCase):
    """O5/O6 typography conditions on a copy of Ket's evidence (as in test_gate_and_quality.Synthetic)."""
    def setUp(self):
        self.root = Path(tempfile.mkdtemp()); r = self.root
        for rel in ('brands/ket', 'photos/ket/own', 'docs/plans/ket-yoga-research.md', 'docs/plans/ket-yoga-plan.md', 'skills/ket-yoga/SKILL.md'):
            src, dst = Path(L) / rel, r / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            (shutil.copytree(src, dst, ignore=shutil.ignore_patterns('flow', 'kit-*', 'week-*', 'weeks', 'dec*')) if src.is_dir() else shutil.copy(src, dst))
        self.cfg = json.loads((r / 'brands/ket/brand.json').read_text())
    def tearDown(self): shutil.rmtree(self.root, ignore_errors=True)
    def o5(self, cfg=None, look=None):
        (self.root / 'brands/ket/brand.json').write_text(json.dumps(cfg or self.cfg))
        if look is not None:
            d = json.loads((self.root / 'brands/ket/onboarding.json').read_text()); d['look']['typography'] = look
            (self.root / 'brands/ket/onboarding.json').write_text(json.dumps(d))
        return next(why for s, ok, why in gate.report(self.root, 'ket')[0] if s == 'O5 identity')

    def test_ket_passes(self): self.assertEqual(self.o5(), '')

    def test_samples_only_face_is_refused(self):
        self.assertIn('licence', self.o5(dict(self.cfg, head_face='coronet')))

    def test_same_face_under_another_file_name(self):
        other = self.root / 'brands/nish'; other.mkdir(parents=True)
        (other / 'brand.json').write_text(json.dumps({'flat': '#000000', 'head_font': 'display', 'head_file': 'fonts/olive.ttf'}))
        self.assertIn('already nish', self.o5(dict(self.cfg, head_face='olive')))
        self.assertIn('already nish', self.o5(dict(self.cfg, head_font='display', head_file='fonts/armenian-olive-unicode/ArmenianOliveU-Bold.ttf')))

    def test_recorded_typography_must_match_brand_json(self):
        self.assertIn('not what brand.json renders', self.o5(look={'head_face': 'bebas', 'why': 'x'}))
        self.assertIn('why', self.o5(look={'head_face': 'noto-serif-armenian'}))
        self.assertEqual(self.o5(look={'head_face': 'noto-serif-armenian', 'why': 'calm serif from the studio references'}), '')

    def test_approved_typography_drift(self):
        d = json.loads((self.root / 'brands/ket/onboarding.json').read_text())
        d['approval'] = {'status': 'approved', 'typography': typography.decision(self.cfg)}
        (self.root / 'brands/ket/onboarding.json').write_text(json.dumps(d))
        self.assertEqual(typography.drift(self.root, 'ket', self.cfg), [])
        self.assertTrue(typography.drift(self.root, 'ket', dict(self.cfg, head_face='bahamas')))
        self.assertEqual(typography.approved(self.root, 'ket')['head_face'], 'noto-serif-armenian')


@unittest.skipUnless(HAS_NODE, 'node + playwright-core not installed')
class Render(unittest.TestCase):
    """Real renders through kit/make.py: the browser proves which font file drew each letter."""
    B = Path(L) / 'brands/test-typo'

    @classmethod
    def setUpClass(cls):
        (cls.B / 'weeks').mkdir(parents=True, exist_ok=True)
    @classmethod
    def tearDownClass(cls): shutil.rmtree(cls.B, ignore_errors=True)

    def render(self, extra, posts, face=None):
        b = {'name': 'TEST TYPO', 'flat': '#2F4A3A', 'ink': '#F3EBDD', 'tone': '24,36,28', 'foot': ['', ''], 'photos': 'photos/test-cafe/own', 'skill': 'skills/test-cafe/SKILL.md'}
        (self.B / 'brand.json').write_text(json.dumps(dict(b, **extra)))
        wk = 'trial-' + str(abs(hash(json.dumps([extra, posts]))))[:8]
        (self.B / f'weeks/{wk}.json').write_text(json.dumps({'posts': posts}, ensure_ascii=False))
        r = subprocess.run([sys.executable, L + 'kit/make.py', 'test-typo', wk, '--again'] + (['--face', face] if face else []), capture_output=True, text=True, cwd=L,
                           env={k: v for k, v in os.environ.items() if k != 'ARAM_STAGE'})
        out = self.B / (f'kit-{wk}--{face}' if face else f'kit-{wk}')
        return r, (out / 'checks.txt').read_text() if (out / 'checks.txt').exists() else r.stdout + r.stderr

    def test_missing_mark_is_caught_twice(self):
        r, checks = self.render({'head_face': 'bebas'}, [{'name': 'p1', 't': 'flat', 'size': 80, 'head': 'ԻՆՉՈ՞Ւ ՀԻՄԱ'}])
        self.assertEqual(r.returncode, 1)
        self.assertIn('MISSING-GLYPH «՞»', checks)                           # before rendering, from the registry
        self.assertIn('FONT-SUBST', checks)                                   # in the browser: another font drew it

    def test_face_and_partner_are_really_used(self):
        r, checks = self.render({'head_face': 'olive'}, [{'name': 'p1', 't': 'flat', 'size': 70, 'head': 'ՍԵՂԱՆ SALE'}])
        self.assertEqual(r.returncode, 0, checks)
        self.assertIn('Armenian Olive U', checks); self.assertIn('Train One', checks); self.assertIn('CHECKS OK', checks)

    def test_legacy_display_brand_is_verified(self):
        r, checks = self.render({'head_font': 'display', 'head_file': 'fonts/bahamas.ttf', 'head_latin': 'Squada One', 'head_lh': 1.08},
                                [{'name': 'p1', 't': 'flat', 'size': 70, 'head': 'Բուդապեշտ BUD 410'}])
        self.assertEqual(r.returncode, 0, checks); self.assertIn('ArmBahamasU', checks); self.assertIn('Squada One', checks)

    def test_fit_shrinks_or_flags(self):
        r, checks = self.render({}, [{'name': 'p1', 't': 'flat', 'size': 92, 'fit': True, 'box': [76, 400, 700], 'head': 'ՀԱՐՍԱՆՅԱՑ ՍԵՂԱՆԻ ՁԵՎԱՎՈՐՈՒՄ'}])
        self.assertIn('FIT does not fit', checks)
        r, checks = self.render({}, [{'name': 'p1', 't': 'flat', 'size': 92, 'fit': True, 'box': [76, 400, 900], 'head': 'ՍԵՂԱՆԻ ՁԵՎԱՎՈՐՈՒՄ'}])
        self.assertEqual(r.returncode, 0, checks)
        px = int(next(l for l in checks.splitlines() if 'ՍԵՂԱՆԻ' in l).split('px')[0].split()[-1])
        self.assertLess(px, 92); self.assertGreaterEqual(px, 56)

    def test_face_trial_flag_is_debug_only(self):
        (self.B / 'brand.json').write_text(json.dumps({'name': 'T', 'flat': '#000000', 'ink': '#ffffff', 'tone': '0,0,0', 'photos': 'photos/test-cafe/own'}))
        (self.B / 'weeks/x.json').write_text(json.dumps({'posts': [{'name': 'p1', 't': 'flat', 'head': 'Փորձ'}]}))
        r = subprocess.run([sys.executable, L + 'kit/make.py', 'test-typo', 'x', '--again', '--face', 'bahamas'], capture_output=True, text=True, cwd=L, env=dict(os.environ, ARAM_STAGE='flow-build'))
        self.assertNotEqual(r.returncode, 0); self.assertIn('debug option', r.stdout + r.stderr)

    def test_production_render_refuses_a_samples_only_face(self):
        (self.B / 'brand.json').write_text(json.dumps({'name': 'T', 'flat': '#000000', 'ink': '#ffffff', 'tone': '0,0,0', 'photos': 'photos/test-cafe/own', 'head_face': 'coronet'}))
        (self.B / 'weeks/y.json').write_text(json.dumps({'posts': [{'name': 'p1', 't': 'flat', 'head': 'Փորձ'}]}))
        r = subprocess.run([sys.executable, L + 'kit/make.py', 'test-typo', 'y', '--again'], capture_output=True, text=True, cwd=L, env=dict(os.environ, ARAM_STAGE='flow-build'))
        self.assertNotEqual(r.returncode, 0); self.assertIn('samples-only', r.stdout + r.stderr)

    def test_a_font_that_does_not_load_is_reported(self):
        d = Path(tempfile.mkdtemp()); (d / 'broken.ttf').write_text('not a font')
        try:
            (d / 'fonts.json').write_text(json.dumps({'aliases': {'F-broken': ['Broken']}}))
            (d / 'index.html').write_text("<!doctype html><meta charset=utf-8><style>@font-face{font-family:'F-broken';src:url('broken.ttf')}</style>"
                                          "<section data-face=broken><div style=\"font-family:'F-broken'\">Բարև</div></section><script>document.fonts.ready.then(()=>{window.READY=true})</script>")
            r = subprocess.run(['node', L + 'kit/specimen.mjs', str(d), '--sheet-only'], cwd=fonts.node_cwd(), capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertIn('FONT-LOAD', r.stdout)
        finally: shutil.rmtree(d, ignore_errors=True)


if __name__ == '__main__': unittest.main()
