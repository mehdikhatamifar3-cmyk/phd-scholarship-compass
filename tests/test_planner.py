"""Behavioural checks for uncertain scoring, profile safety and useful coaching."""

import json
import unittest

from compass.content import AREAS, QUESTIONS
from compass.engine import assess, action_plan
from compass.profiles import blank_answers, CONTEXT_DEFAULTS, example_profile, parse_profile, serialise
from compass.reports import printable_report

def developed_profile():
    answers = {q.id:"4" for q in QUESTIONS}
    answers["grades"] = "outstanding"
    return answers

class PlannerTests(unittest.TestCase):
    def test_unanswered_is_uncertainty_not_zero_achievement(self):
        result = assess(blank_answers())
        self.assertFalse(result.started)
        self.assertEqual((result.low,result.high),(0,100))
        self.assertTrue(all(r.strength is None for r in result.areas))

    def test_answering_one_area_does_not_score_other_areas_as_failures(self):
        answers = blank_answers() | {"thinking":"4"}
        result = assess(answers)
        self.assertGreater(result.high,result.low)
        self.assertTrue(all(r.strength is None for r in result.areas if r.id != "skills"))

    def test_published_weight_totals_and_internal_weight_totals(self):
        self.assertEqual(sum(a.maximum for a in AREAS),100)
        for a in AREAS:
            self.assertEqual(sum(q.weight for q in QUESTIONS if q.area == a.id),100)

    def test_academic_grade_bands_apply_conservative_app_ceiling(self):
        answers = developed_profile()
        excellent = assess(answers).areas[0]
        strong = assess(answers | {"grades":"strong"}).areas[0]
        lower = assess(answers | {"grades":"low"}).areas[0]
        self.assertEqual((excellent.ceiling,strong.ceiling,lower.ceiling),(50,42,37))
        self.assertLessEqual(strong.high,42)
        self.assertLessEqual(lower.high,37)

    def test_unknown_grade_does_not_trigger_low_ceiling(self):
        result=assess(developed_profile() | {"grades":"unknown"}).areas[0]
        self.assertEqual(result.ceiling,50)
        self.assertGreater(result.high,result.low)

    def test_qualification_and_grade_disagreement_keeps_conservative_ceiling(self):
        result=assess(developed_profile() | {"qualification":"3"}).areas[0]
        self.assertEqual(result.ceiling,42)

    def test_unavailable_rank_and_awards_can_be_neutral(self):
        unknown=assess(developed_profile() | {"standing":"unknown","recognition":"unknown"}).areas[0]
        neutral=assess(developed_profile() | {"standing":"na","recognition":"na"}).areas[0]
        self.assertGreaterEqual(neutral.low,unknown.low)
        self.assertEqual(neutral.answered,neutral.total)
        self.assertEqual(neutral.strength,1)

    def test_more_papers_cannot_add_automatic_points(self):
        answers=developed_profile()
        before=assess(answers)
        for status in ("No paper yet","Submitted / under review","Accepted / published"):
            action_plan(answers, CONTEXT_DEFAULTS | {"publication_status":status})
            self.assertEqual(assess(answers),before)

    def test_coaching_for_weak_outputs_includes_collaboration_and_validation(self):
        actions=action_plan(developed_profile() | {"outputs":"1"}, CONTEXT_DEFAULTS)
        output=next(a for a in actions if a['id']=='outputs')
        self.assertIn('Collaborate',output['action'])
        self.assertIn('validation',output['action'])

    def test_submitted_paper_is_not_described_as_accepted(self):
        actions=action_plan(developed_profile(), CONTEXT_DEFAULTS | {"publication_status":"Submitted / under review"})
        pub=next(a for a in actions if a['id']=='publication_path')
        self.assertIn('not an accepted',pub['action'])

    def test_ranges_stay_bounded_and_monotonic_for_skills(self):
        prior=-1
        for level in range(5):
            answers=blank_answers() | {q.id:str(level) for q in QUESTIONS if q.area=='skills'}
            r=assess(answers)
            self.assertLessEqual(0,r.low)
            self.assertLessEqual(r.low,r.high)
            self.assertLessEqual(r.high,100)
            self.assertGreaterEqual(r.low,prior)
            prior=r.low

    def test_profile_roundtrip_and_progress(self):
        answers,context,_=example_profile()
        restored=parse_profile(serialise(answers,context,{'outputs'}).encode())
        self.assertEqual(restored,(answers,context,{'outputs'}))

    def test_invalid_profile_types_codes_and_versions_are_rejected(self):
        bad=[b'not json',b'[]',b'{}',json.dumps({'schema_version':1,'answers':{'grades':'999'}}).encode(),json.dumps({'schema_version':1,'context':{'theme':'invented'}}).encode(),json.dumps({'schema_version':1,'completed_actions':['invented']}).encode(),b'x'*100001]
        for payload in bad:
            with self.subTest(payload=payload[:60]),self.assertRaises(ValueError):
                parse_profile(payload)

    def test_report_escapes_profile_text(self):
        html=printable_report(blank_answers(), CONTEXT_DEFAULTS | {'topic':'<script>alert(1)</script>'})
        self.assertNotIn('<script>',html)
        self.assertIn('&lt;script&gt;',html)
        self.assertIn('not supporting evidence',html)

    def test_improving_selected_item_never_reduces_its_area_range(self):
        answers,_,_=example_profile()
        for q in QUESTIONS:
            if q.id=='grades':
                continue
            baseline=assess(answers)
            improved=assess(answers | {q.id:'4'})
            self.assertGreaterEqual(improved.low,baseline.low)
            self.assertGreaterEqual(improved.high,baseline.high)

if __name__=='__main__':
    unittest.main()
