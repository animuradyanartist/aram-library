"""Tests for Aram's weekly flow (kit/aram_flow.py): planner -> architect -> art director.
The model is a fake; the picture in test_one_post_change_keeps_the_others is really rendered by kit/make.py.
Run: python -m unittest tests/test_aram_flow.py -v
"""
import datetime as dt, glob, json, os, shutil, sys, tempfile, unittest
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, L + 'kit')
import re
import aram_model, aram_flow as F, quality

def passing_review(n, dims=tuple(quality.DIMENSIONS), score=9):
    return {'ok': True, 'seen_at': ['full', '320'], 'first_seen': 'synthetic fixture', 'defects': [],
            'slides': [{'slide': i, 'scores': {k: {'score': score, 'evidence': 'synthetic fixture'} for k in dims}, 'defects': []} for i in range(1, n + 1)]}

FIXTURE = {'notes': 'test fixture', 'images': ['brands/test-cafe/refs/deep/r01.png'], 'look': {'concept': 'test'}, 'plan': None, 'photos_dir': 'photos/test-cafe/own', 'photo_rule': None, 'level': 'production', 'look_approved': True}


WEEK = '2026-12-14'
SUNDAY = dt.datetime(2026, 12, 13, 6, 5, tzinfo=dt.timezone.utc)      # 10:05 in Yerevan
GETAP_MD = '''# Test plan
## Post 1, Monday 7 December: picture

**«Ի՞նչ կա Գետափում»**

A walk round the house and the garden, «ամեն ինչ մեկ տեղում».

**Why this post:** test.
'''


def post(day, fmt, q, promise, head, topic, angle, photo=None):
    return {'day': day, 'format': fmt, 'audience': 'couples in Yerevan', 'goal': 'bookings', 'idea': promise, 'question': q, 'promise': promise,
            'angle': angle, 'topic': topic, 'headline_draft': head, 'materials': [{'kind': 'photo', 'need': 'the room', 'have': photo}],
            'unconfirmed': [], 'differs_from': [{'earlier': 'none', 'how': 'first plan'}]}


PLAN = [post('2026-12-15', 'picture', 'Որտե՞ղ նստել երեկոյան', 'Պատուհանի մոտ սեղանը ձերն է', 'Պատուհանի մոտ սեղանը', 'tables', 'invite', 'res005'),
        post('2026-12-17', 'carousel', 'Ո՞վ է պատրաստում ուտեստները', 'Ծանոթացեք խոհարարին', 'Խոհարարը մոտիկից', 'kitchen', 'people', 'res001'),
        post('2026-12-19', 'simple', 'Ո՞րն է ձեր սիրելի ուտեստը', 'Պատմեք մեզ ձեր ընտրությունը', 'Ձեր սիրելի ուտեստը', 'audience', 'question')]
NEW_P2 = post('2026-12-17', 'carousel', 'Ինչպե՞ս ամրագրել սեղան', 'Գրեք Instagram-ով և սեղանը պատրաստ է', 'Սեղան մեկ նամակով', 'booking', 'how-to', 'res002')


class Fake:
    def __init__(self, plan=None, replan=None, brief_return=()):
        self.plan, self.replan, self.ret, self.seen = plan or [PLAN], replan or [NEW_P2], set(brief_return), []
    def __call__(self, purpose, system, text, images):
        self.seen.append((purpose, text, images))
        if purpose.startswith('plan'): return {'posts': json.loads(json.dumps(self.plan[min(len([s for s in self.seen if s[0].startswith('plan')]) - 1, len(self.plan) - 1)]))}
        if purpose.startswith('replan'): return {'post': json.loads(json.dumps(self.replan[min(len([s for s in self.seen if s[0].startswith('replan')]) - 1, len(self.replan) - 1)]))}
        if purpose.startswith('brief'):
            p = json.loads(text.split('THE POST (build the brief for exactly this):\n', 1)[1].split('\n', 1)[0])
            if p['topic'] in self.ret: return {'status': 'return_to_planner', 'return_reason': 'no photo of the real thing', 'missing_shot': 'the real kitchen'}
            on = {'headline': p['headline_draft']}
            return {'status': 'ready', 'first_glance': 'x', 'action': 'write', 'format': p['format'], 'needs_picture': p['format'] == 'picture',
                    'photo': {'id': 'res005', 'shows': 'a table'} if p['format'] == 'picture' else None, 'on_picture': on,
                    'slides': [{'role': r, 'headline': p['headline_draft']} for r in ('cover', 'body', 'cta')] if p['format'] == 'carousel' else None,
                    'caption': 'c', 'main_visual': 'photo', 'reading_order': ['head'], 'check_for_art_director': ['headline readable']}
        if purpose in ('design', 'fix'):
            return {'posts': [{'name': 'p1', 't': 'photo', 'photo': 'res005', 'pos': '50% 50%', 'tone': {'top': 0, 'bot': .6}, 'box': [76, 980, 900], 'size': 60, 'head': 'ՊԱՏՈՒՀԱՆԻ ՄՈՏ ՍԵՂԱՆԸ', 'ref': {'file': 'r01.png', 'takes': 'headline low on the calm table edge'}}], 'caption': 'c'}
        if purpose.startswith('judge-'):
            dims = tuple(json.loads(re.search(r'Rubric \(score only these\): (\{.*?\})\n', text).group(1)))
            n = int(re.search(r'(\d+) (?:images|slide images)', text).group(1)); n = n if purpose == 'judge-feed' else n // 2
            return passing_review(n, dims, getattr(self, 'score', 9))
        if purpose == 'verify': return dict(passing_review(len(images) // 2), verified=[])
        raise AssertionError(purpose)


def cb(n, data): return {'update_id': n, 'callback_query': {'id': str(n), 'data': data, 'message': {'chat': {'id': 77}}}}


class Flow(unittest.TestCase):
    def setUp(self):
        from unittest.mock import patch
        p = patch('gate.require', side_effect=lambda root, brand, level='production': dict(FIXTURE, level=level))   # test-cafe is a test brand without onboarding evidence
        p.start(); self.addCleanup(p.stop)
        q = patch.object(quality, 'FRESH', quality.FRESH + ('fake',))      # the fake reviewer stands in for a fresh one here; test_authored_reviews_never_deliver checks the real rule
        q.start(); self.addCleanup(q.stop)
        self.tmp = tempfile.mkdtemp(); F.STATE_ROOT = self.tmp + '/'
        self.cfg = {'owner_chat_id': None, 'defaults': {'tz': 'Asia/Yerevan', 'sunday_hour': 10, 'formats': ['picture', 'carousel', 'simple']},
                    'brands': {'test-cafe': {'enrolled': True, 'chat_id': 77}}}
    def tearDown(self):
        aram_model.set_fake(None); shutil.rmtree(self.tmp, ignore_errors=True)
        for p in glob.glob(L + 'brands/test-cafe/weeks/flow-*.json'): os.remove(p)
        for p in glob.glob(L + 'brands/test-cafe/kit-flow-*'): shutil.rmtree(p)
    def go(self, fake=None):
        self.fake = fake or Fake(); aram_model.set_fake(self.fake)
        return F.run_sunday(SUNDAY, cfg=self.cfg)
    def st(self): return F.load('test-cafe', WEEK)
    def plans_sent(self): return [m for m in self.st()['outbox'] if m['key'].startswith('plan:')]

    def test_sunday_run_is_due_only_on_sunday_after_the_hour_and_idempotent(self):
        aram_model.set_fake(Fake())
        self.assertIn('not due', F.run_sunday(SUNDAY - dt.timedelta(hours=2), cfg=self.cfg)[0]['result'])     # 08:05 Yerevan
        self.assertIn('not due', F.run_sunday(SUNDAY - dt.timedelta(days=1), cfg=self.cfg)[0]['result'])      # Saturday
        r1 = self.go(); r2 = F.run_sunday(SUNDAY + dt.timedelta(hours=3), cfg=self.cfg)
        self.assertEqual(r1[0]['week'], WEEK); self.assertIn('sent', r1[0]['result']); self.assertIn('already planned', r2[0]['result'])
        self.assertEqual(len(self.plans_sent()), 1); self.assertEqual([p for p, *_ in self.fake.seen], ['plan'])
        msg = self.plans_sent()[0]['request']; self.assertEqual(msg['chat_id'], 77); self.assertIn('approve:test-cafe:2026-12-14:1', json.dumps(msg))
        self.assertTrue(os.path.exists(F.wdir('test-cafe', WEEK) + 'notes.md'))

    def test_double_approve_does_nothing_twice(self):
        self.go()
        a = F.handle_update(cb(1, f'approve:test-cafe:{WEEK}:1'), self.cfg); b = F.handle_update(cb(2, f'approve:test-cafe:{WEEK}:1'), self.cfg); c = F.handle_update(cb(1, f'approve:test-cafe:{WEEK}:1'), self.cfg)
        self.assertEqual(a['result'], 'v1 approved'); self.assertIn('already approved', b['result']); self.assertIn('duplicate', c['result'])
        st = self.st(); self.assertEqual(len(st['approvals']), 1); self.assertEqual(len([m for m in st['outbox'] if m['key'] == 'approved:v1']), 1)
        F.make_briefs('test-cafe', WEEK, self.cfg); n = len(self.fake.seen); F.make_briefs('test-cafe', WEEK, self.cfg)
        self.assertEqual(len(self.fake.seen), n)     # briefs not made again

    def test_one_post_change_keeps_the_others(self):
        self.go()
        F.handle_update(cb(1, f'approve:test-cafe:{WEEK}:1'), self.cfg); F.make_briefs('test-cafe', WEEK, self.cfg)
        built = F.build_post('test-cafe', WEEK, 'p1', self.cfg)
        self.assertEqual(built['result'], 'ready for publish approval'); png = L + built['files'][0]; self.assertTrue(os.path.exists(png))
        self.assertTrue(any(c.startswith('kit/make.py automatic checks: CHECKS OK') for c in built['checks']))
        before = self.st()
        r = F.handle_update({'update_id': 2, 'message': {'chat': {'id': 77}, 'text': 'երկրորդ պոստի թեման փոխեք', 'reply_to_message': {'message_id': self.plans_sent()[0]['id']}}}, self.cfg)
        self.assertIn('v2 sent', r['result']); self.assertEqual(self.st()['approved'], 1)       # v1 stays approved until v2 is
        F.handle_update(cb(3, f'approve:test-cafe:{WEEK}:2'), self.cfg)
        res = {x['post']: x['result'] for x in F.make_briefs('test-cafe', WEEK, self.cfg)}
        self.assertTrue(res['p1'].startswith('kept') and res['p3'].startswith('kept')); self.assertEqual(res['p2'], 'brief ready')
        st = self.st(); v1, v2 = F.version(st, 1)['posts'], F.version(st, 2)['posts']
        self.assertEqual([v1[0], v1[2]], [v2[0], v2[2]]); self.assertNotEqual(v1[1]['rev'], v2[1]['rev'])
        self.assertEqual(st['briefs']['p1'], before['briefs']['p1']); self.assertEqual(st['briefs']['p3'], before['briefs']['p3'])
        again = F.build_post('test-cafe', WEEK, 'p1', self.cfg); self.assertIn('already built', again['result'])
        self.assertEqual(st['rejected'][0]['post']['headline_draft'], PLAN[1]['headline_draft'])

    def test_architect_gets_the_approved_version(self):
        self.go(); F.handle_update(cb(1, f'change:test-cafe:{WEEK}:1:p2'), self.cfg)    # v2 exists, nothing approved yet
        with self.assertRaises((SystemExit, F.gate.WorkflowBlocked)): F.make_briefs('test-cafe', WEEK, self.cfg)
        F.handle_update(cb(2, f'approve:test-cafe:{WEEK}:2'), self.cfg); F.make_briefs('test-cafe', WEEK, self.cfg)
        texts = [t for p, t, _ in self.fake.seen if p == 'brief']
        self.assertTrue(all('version 2.' in t for t in texts)); self.assertTrue(any(NEW_P2['headline_draft'] in t for t in texts))
        self.assertFalse(any(PLAN[1]['headline_draft'] in t.split('THE POST')[1] for t in texts))
        b = json.load(open(F.wdir('test-cafe', WEEK) + self.st()['briefs']['p2']['file']))
        self.assertEqual(b['plan_version'], 2); self.assertEqual(b['post']['headline_draft'], NEW_P2['headline_draft'])
        chain = F.chain('test-cafe', WEEK); self.assertEqual(chain['approved_plan_version'], 2); self.assertEqual(chain['posts'][1]['brief_plan_v'], 2)

    def test_stale_reply_never_replaces_a_newer_approval(self):
        self.go(); F.handle_update(cb(1, f'replace:test-cafe:{WEEK}:1:p2'), self.cfg)
        r = F.handle_update(cb(2, f'approve:test-cafe:{WEEK}:1'), self.cfg); self.assertIn('stale', r['result']); self.assertIsNone(self.st()['approved'])
        F.handle_update(cb(3, f'approve:test-cafe:{WEEK}:2'), self.cfg)
        for n, data in ((4, f'approve:test-cafe:{WEEK}:1'), (5, f'change:test-cafe:{WEEK}:1:p3')):
            self.assertIn('stale', F.handle_update(cb(n, data), self.cfg)['result'])
        st = self.st(); self.assertEqual(st['approved'], 2); self.assertEqual(F.latest(st), 2)
        self.assertEqual(F.handle_update({'update_id': 6, 'plan': f'test-cafe:{WEEK}:1', 'message': {'chat': {'id': 77}, 'text': '1'}}, self.cfg)['result'][:5], 'stale')

    def test_semantic_repeat_is_rejected_and_a_new_fact_question_is_not(self):
        old = {'question': 'Ի՞նչ կա Գետափում', 'promise': 'Տունը, այգին և գետը՝ մեկ տեղում', 'topic': 'place', 'angle': 'tour'}
        self.assertTrue(F.repeat_of({'question': 'Ի՞նչ կգտնեք Գետափում', 'promise': 'Տունը, այգին և գետը մեկ տեղում', 'topic': 'place', 'angle': 'list'}, old))
        cap = {'question': 'Քանի՞ սենյակ կա տանը', 'promise': 'Տունը ընդունում է մինչև 12 հյուր', 'topic': 'capacity', 'angle': 'fact'}
        self.assertIsNone(F.repeat_of({'question': 'Բոլոր ընկերներով կտեղավորվե՞նք մեկ տանը', 'promise': 'Ընկերների խումբը՝ մինչև 12 հոգի, մեկ տանը', 'topic': 'capacity', 'angle': 'friends'}, cap))
        md = self.tmp + '/old-plan.md'; open(md, 'w').write(GETAP_MD); self.cfg['brands']['test-cafe']['plan_md'] = md
        rep = [dict(PLAN[0], question='Ի՞նչ կգտնեք Գետափում', promise='Ի՞նչ կա Գետափում ամեն ինչ մեկ տեղում', headline_draft='Ի՞նչ կգտնեք Գետափում')] + PLAN[1:]
        self.go(Fake(plan=[rep, PLAN]))
        self.assertEqual([p for p, *_ in self.fake.seen], ['plan', 'plan-fix'])
        self.assertIn('repeats old-plan.md post 1', self.fake.seen[1][1])
        self.assertEqual(F.version(self.st(), 1)['posts'][0]['headline_draft'], PLAN[0]['headline_draft'])

    def test_brief_returned_to_the_planner_others_go_on(self):
        self.go(Fake(brief_return={'kitchen'})); F.handle_update(cb(1, f'approve:test-cafe:{WEEK}:1'), self.cfg)
        res = {x['post']: x['result'] for x in F.make_briefs('test-cafe', WEEK, self.cfg)}
        self.assertIn('returned to the planner', res['p2']); self.assertEqual(res['p1'], 'brief ready'); self.assertEqual(res['p3'], 'brief ready')
        st = self.st(); self.assertEqual(F.latest(st), 2); self.assertEqual(st['approved'], 1); self.assertIn('p2', st['returned'])

    def test_authored_reviews_never_deliver(self):
        from unittest.mock import patch
        self.go(); F.handle_update(cb(1, f'approve:test-cafe:{WEEK}:1'), self.cfg); F.make_briefs('test-cafe', WEEK, self.cfg)
        with patch.object(quality, 'FRESH', ('api', 'cli', 'handoff')):
            built = F.build_post('test-cafe', WEEK, 'p1', self.cfg)
        self.assertTrue(built['result'].startswith('held: the reviews were not from fresh reviewers'))
        self.assertFalse([m for m in self.st()['outbox'] if m['key'].startswith('post:')])      # nothing offered for publishing

    def test_low_scores_are_held_after_the_allowed_fix(self):
        f = Fake(); f.score = 7; self.go(f)
        F.handle_update(cb(1, f'approve:test-cafe:{WEEK}:1'), self.cfg); F.make_briefs('test-cafe', WEEK, self.cfg)
        built = F.build_post('test-cafe', WEEK, 'p1', self.cfg)
        self.assertEqual(built['result'], 'held: defects left after the allowed fixes')
        purposes = [p for p, *_ in self.fake.seen]
        self.assertEqual(sum(p.startswith('judge-') for p in purposes), 3)       # ONE judges round, at most three reviewers (owner, 9 Dec 2026)
        self.assertEqual(purposes.count('fix'), quality.MAX_FIXES); self.assertEqual(purposes.count('verify'), quality.MAX_FIXES)

    def test_build_without_approved_plan_is_held(self):
        self.go()
        with self.assertRaises(F.gate.WorkflowBlocked): F.build_post('test-cafe', WEEK, 'p1', self.cfg)

    def test_request_goes_through_the_same_chain(self):
        aram_model.set_fake(Fake(plan=[[PLAN[0]]]))
        r = F.request('test-cafe', ['picture'], cfg=self.cfg, now=SUNDAY)
        self.assertTrue(r['week'].startswith(WEEK + '-r')); self.assertIn('sent', r['result'])
        st = F.load('test-cafe', r['week']); self.assertEqual(st['formats'], ['picture']); self.assertEqual(st['kind'], 'request')
        with self.assertRaises(F.gate.WorkflowBlocked): F.build_post('test-cafe', r['week'], 'p1', self.cfg)   # not approved yet
        for bad in (['package-6'], ['editorial template'], []):
            with self.assertRaises(F.gate.WorkflowBlocked): F.request('test-cafe', bad, cfg=self.cfg, now=SUNDAY)
        with self.assertRaises(F.gate.WorkflowBlocked): F.request('test-cafe', ['picture', 'carousel'], look_test=True, cfg=self.cfg, now=SUNDAY)

    def test_new_post_button_routes_to_request(self):
        aram_model.set_fake(Fake(plan=[[PLAN[0]]]))
        r = F.handle_update({'update_id': 9, 'message': {'chat': {'id': 77}, 'text': '➕ Նոր փոստ'}}, self.cfg)
        self.assertIn('-r', r['week']); self.assertEqual(F.load('test-cafe', r['week'])['formats'], ['picture'])

    def test_text_replies_are_understood(self):
        self.assertEqual(F.parse_text('երկրորդ պոստի թեման փոխեք', 3), {'action': 'replace', 'post': 'p2'})
        self.assertEqual(F.parse_text('3-րդ փոստը փոխեք, ավելի կարճ', 3), {'action': 'change', 'post': 'p3'})
        self.assertEqual(F.parse_text('Հաստատում եմ', 3), {'action': 'approve'})
        self.assertEqual(F.parse_text('բարև, ինչպե՞ս եք', 3), {'action': 'unclear'})


if __name__ == '__main__': unittest.main()
