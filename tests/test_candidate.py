"""Boundary and integrity tests for the supervisor-specific self-check."""
import json
import unittest
from urllib.parse import urlparse,parse_qs,unquote
from compass.content import QUESTIONS
from compass.candidate import (
    TOPICS,SOLVERS,EMAIL,SCHOLARSHIP,new_candidate,fit_checks,
    scholarship_result,email_draft,email_url,save_candidate,load_candidate,
)

def prepared():
    f=new_candidate()['fit']
    f.update(interests=[TOPICS[0]],degree='research_masters',cfd='project',solvers=[SOLVERS[1]],coding='basic',ai='basic',gpa_basis='percentage',gpa_value=86.0,papers=2,english='certificate')
    return f

def check(fit,key):
    return next(c for c in fit_checks(fit) if c.id==key)

class CandidateTests(unittest.TestCase):
    def test_blank_is_unexplored_not_a_rejection(self):
        self.assertTrue(all(c.strength is None for c in fit_checks(new_candidate()['fit'])))

    def test_preferred_profile_is_eight_described_preferences(self):
        self.assertEqual(sum(c.met for c in fit_checks(prepared())),8)

    def test_gpa_target_is_strictly_above_85(self):
        f=prepared()
        for grade,met in [(84.9,False),(85,False),(85.1,True)]:
            self.assertEqual(check(f|{'gpa_value':grade},'grades').met,met)

    def test_unknown_foreign_equivalence_is_neutral(self):
        self.assertIsNone(check(prepared()|{'gpa_basis':'other'},'grades').strength)

    def test_two_papers_meet_minimum_one_does_not(self):
        self.assertFalse(check(prepared()|{'papers':1},'papers').met)
        self.assertTrue(check(prepared()|{'papers':2},'papers').met)
        self.assertTrue(check(prepared()|{'papers':3},'papers').met)

    def test_cfd_requires_project_experience_and_a_solver(self):
        f=prepared()
        self.assertFalse(check(f|{'solvers':[]},'cfd').met)
        self.assertFalse(check(f|{'cfd':'intro'},'cfd').met)
        self.assertTrue(check(f,'cfd').met)

    def test_basic_coding_and_ai_are_sufficient_for_the_stated_target(self):
        self.assertTrue(check(prepared(),'coding').met)
        self.assertTrue(check(prepared(),'ai').met)

    def test_english_preparation_is_not_a_certificate(self):
        self.assertFalse(check(prepared()|{'english':'preparing'},'english').met)
        self.assertFalse(check(prepared()|{'english':'results'},'english').met)
        self.assertTrue(check(prepared()|{'english':'exempt'},'english').met)

    def test_email_draft_uses_the_actual_profile_and_correct_recipient(self):
        f=prepared()|{'papers':1}
        url=urlparse(email_url(f))
        body=parse_qs(url.query)['body'][0]
        self.assertEqual(url.path,EMAIL)
        self.assertIn('1 published journal paper',body)
        self.assertIn('online interview',body)
        self.assertNotIn('I meet all',body)

    def test_blank_email_does_not_invent_qualifications(self):
        text=email_draft(new_candidate()['fit'])
        self.assertIn('Add your academic result',text)
        self.assertNotIn('86%',text)

    def test_scholarship_starts_without_a_numeric_claim(self):
        result=scholarship_result(new_candidate()['scholarship'])
        self.assertFalse(result['started'])
        self.assertEqual((result['low'],result['high']),(0,100))

    def test_all_scholarship_combinations_are_bounded(self):
        for question in QUESTIONS:
          for option in question.options:
            result=scholarship_result(new_candidate()['scholarship'] | {question.id:option.code})
            self.assertLessEqual(0,result['low'])
            self.assertLessEqual(result['low'],result['high'])
            self.assertLessEqual(result['high'],100)

    def test_first_stage_never_awards_scholarship_points(self):
        state=new_candidate()
        before=scholarship_result(state['scholarship'])
        state['fit']=prepared()|{'papers':99}
        self.assertEqual(scholarship_result(state['scholarship']),before)

    def test_saved_profile_roundtrip_keeps_both_stages(self):
        state=new_candidate()
        state['fit']=prepared()
        state['scholarship']['impact']='3'
        self.assertEqual(load_candidate(save_candidate(state).encode()),state)

    def test_mailto_uses_uri_spaces_instead_of_form_plus_signs(self):
        f=prepared()|{'solvers':['STAR-CCM+']}
        uri=email_url(f)
        self.assertNotIn('+',uri)
        self.assertIn('%20',uri)
        self.assertIn('%0D%0A',uri)
        self.assertIn('%2B',uri)
        # Outlook decodes percent escapes; this deliberately avoids parse_qs,
        # which would hide a regression by translating '+' to spaces itself.
        decoded={unquote(k):unquote(v) for k,v in (part.split('=',1) for part in urlparse(uri).query.split('&'))}
        self.assertEqual(decoded['body'].replace('\r\n','\n'),email_draft(f))
        self.assertEqual(decoded['subject'],'PhD enquiry — CFD, AI and engineering research')

    def test_journal_heading_is_neutral_in_the_summary_and_email(self):
        c=check(prepared(),'papers')
        self.assertEqual(c.title,'Number of published journal papers')
        self.assertIn('Number of published journal papers: 2 published journal papers',email_draft(prepared()))
        self.assertNotIn('2–3 journal papers:',email_draft(prepared()))

    def test_coaching_refers_to_the_website_instead_of_grs_contact(self):
        text=' '.join(c.suggestion for c in fit_checks(prepared()))
        text+=' '.join(q.help+' '+q.action+' '+q.prepare for q in QUESTIONS)
        self.assertNotIn('GRS',text)

    def test_legacy_two_stage_profile_preserves_fit_without_inventing_detailed_answers(self):
        state=new_candidate()
        state['fit']=prepared()
        state['project']={'topic':'Battery cooling','benefit':'Safer operation'}
        state['scholarship']={'academic':'outstanding','skills':'strong','project':'working','team':'developing'}
        old=json.dumps({'schema_version':2,'candidate':state}).encode()
        loaded=load_candidate(old)
        self.assertEqual(loaded['fit'],state['fit'])
        self.assertEqual(loaded['project'],state['project'])
        self.assertEqual(loaded['scholarship'],new_candidate()['scholarship'])

    def test_original_detailed_profile_can_be_restored(self):
        from compass.profiles import blank_answers,CONTEXT_DEFAULTS,serialise
        answers=blank_answers()|{'grades':'strong','outputs':'3'}
        loaded=load_candidate(serialise(answers,CONTEXT_DEFAULTS).encode())
        self.assertEqual(loaded['scholarship'],answers)

    def test_corrupt_profiles_and_nonfinite_numbers_are_rejected(self):
        bad=[b'[]',b'invalid',b'{}',b'x'*100001]
        for field,value in [('gpa_value',float('nan')),('papers',True),('papers',-1),('gpa_value',101)]:
            state=new_candidate()
            state['fit'][field]=value
            bad.append(save_candidate(state).encode())
        for payload in bad:
            with self.subTest(payload=payload[:45]),self.assertRaises(ValueError): load_candidate(payload)

if __name__=='__main__': unittest.main()
