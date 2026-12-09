import copy, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'kit'))
import quality_gate as Q

def passing_review(n=1):
    return {'ok': True, 'seen_at': ['full','320'], 'first_seen': 'synthetic fixture', 'defects': [],
            'slides': [{'slide': i, 'scores': {k: {'score': 9, 'evidence': 'synthetic fixture'} for k in Q.DIMENSIONS}, 'defects': []} for i in range(1,n+1)]}

class QualityGate(unittest.TestCase):
    def test_complete_nine_passes(self):
        self.assertEqual(Q.review_defects(passing_review(3), 3), [])
    def test_legacy_boolean_cannot_pass(self):
        self.assertTrue(Q.review_defects({'ok': True, 'defects': []}, 1))
    def test_weak_concept_cannot_hide_in_average(self):
        v = passing_review()
        for r in v['slides'][0]['scores'].values(): r['score'] = 10
        v['slides'][0]['scores']['concept']['score'] = 5
        self.assertTrue(Q.review_defects(v, 1))
    def test_weak_slide_cannot_hide_in_deck(self):
        v = passing_review(3)
        v['slides'][2]['scores']['craft']['score'] = 7
        self.assertTrue(Q.review_defects(v, 3))
    def test_average_floor(self):
        v = passing_review()
        v['slides'][0]['scores']['craft']['score'] = 8
        self.assertTrue(Q.review_defects(v, 1))
    def test_missing_evidence_and_invalid_scores(self):
        for score in (True, float('nan'), 11, '9'):
            v = passing_review()
            v['slides'][0]['scores']['hook']['score'] = score
            self.assertTrue(Q.review_defects(v, 1))
        v = passing_review()
        v['slides'][0]['scores']['hook']['evidence'] = ''
        self.assertTrue(Q.review_defects(v, 1))
    def test_missing_slide_or_unresolved_defect(self):
        self.assertTrue(Q.review_defects(passing_review(), 3))
        v = passing_review()
        v['defects'] = [{'element':'headline','problem':'cut off','fix':'move text'}]
        self.assertTrue(Q.review_defects(v, 1))
    def test_missing_phone_review(self):
        v = passing_review()
        v['seen_at'] = ['full']
        self.assertTrue(Q.review_defects(v, 1))

if __name__ == '__main__':
    unittest.main()
