import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kit'))
import aram_flow as flow

class SpecialistQuality(unittest.TestCase):
    def test_images_reach_initial_and_retry_calls(self):
        with patch.object(flow.aram_model, 'ask', side_effect=[{}, {'ready': True}]) as ask:
            answer, problems = flow.ask_plan('system', 'brief', lambda a: [] if a.get('ready') else ['missing'], 'brief', images=['photo.jpg'])
        self.assertEqual(problems, [])
        self.assertTrue(answer['ready'])
        self.assertEqual(len(ask.call_args_list), 2)
        for call in ask.call_args_list:
            self.assertEqual(call.kwargs['images'], ['photo.jpg'])

    def test_text_only_calls_remain_supported(self):
        with patch.object(flow.aram_model, 'ask', return_value={'posts': []}) as ask:
            flow.ask_plan('system', 'plan', lambda a: [], 'plan')
        self.assertEqual(ask.call_args.kwargs['images'], ())

    def test_failed_review_with_no_defects_is_held(self):
        self.assertTrue(flow.review_defects({'ok': False, 'defects': []}))

    def test_invalid_and_incomplete_reviews_are_held(self):
        for review in [None, [], {}, {'ok': True}, {'ok': 'true', 'defects': []}, {'ok': True, 'defects': 'bad'}]:
            with self.subTest(review=review):
                self.assertTrue(flow.review_defects(review))

    def test_declared_pass_with_defects_is_held(self):
        defects = [{'element': 'headline', 'problem': 'clipped'}]
        self.assertEqual(flow.review_defects({'ok': True, 'defects': defects}), defects)

    def test_explicit_clean_pass(self):
        self.assertEqual(flow.review_defects({'ok': True, 'defects': []}), [])

if __name__ == '__main__':
    unittest.main()
