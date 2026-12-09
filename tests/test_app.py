"""Checks for card-controlled enquiry and scholarship workspaces."""
from pathlib import Path
import unittest
from streamlit.testing.v1 import AppTest
from compass.candidate import TOPICS, SOLVERS, fit_checks, new_candidate

APP=Path(__file__).resolve().parents[1]/'streamlit_app.py'

class AppTests(unittest.TestCase):
    def setUp(self):
        self.app=AppTest.from_file(str(APP),default_timeout=20).run()
        self.select_stage('fit')

    def select_stage(self,stage):
        self.app.session_state['selected_stage']=stage
        self.app.run()

    def clean(self):
        self.assertEqual(len(self.app.exception),0,str(self.app.exception))

    def test_landing_hides_workspaces_until_a_card_is_selected(self):
        landing=AppTest.from_file(str(APP),default_timeout=20).run()
        self.assertEqual(len(landing.tabs),0)
        self.assertEqual(len(landing.selectbox),0)
        self.assertIsNone(landing.session_state['selected_stage'])
        self.assertEqual(len(landing.exception),0)

    def test_selected_fit_workspace_has_no_scholarship_form_or_sidebar(self):
        self.clean()
        self.assertEqual(len(self.app.tabs),0)
        self.assertEqual(len(self.app.sidebar.selectbox),0)
        self.assertEqual(len([s for s in self.app.selectbox if s.key.startswith('candidate_scholar_')]),0)

    def test_about_is_an_introduction_with_profile_and_email_links(self):
        from compass.candidate import PROFILE,EMAIL
        from compass.supervisor import BIO
        self.select_stage('about')
        a=self.app
        self.assertEqual(len(a.selectbox),0)
        self.assertEqual(len(a.radio),0)
        self.assertEqual(len(a.number_input),0)
        self.assertTrue(any(x.value==BIO for x in a.markdown))
        self.assertTrue(any(x.url==PROFILE for x in a.get('link_button')))
        self.assertTrue(any(x.url=='mailto:'+EMAIL for x in a.get('link_button')))
        self.assertTrue(any('src="data:image/jpeg;base64,' in x.value for x in a.markdown))
        self.clean()

    def test_about_continue_opens_fit_and_keeps_existing_answers(self):
        a=self.app
        a.selectbox(key='candidate_fit_degree').select('honours').run()
        self.select_stage('about')
        next(b for b in a.button if b.label=='Explore my research fit →').click().run()
        self.assertEqual(a.session_state['selected_stage'],'fit')
        self.assertEqual(a.selectbox(key='candidate_fit_degree').value,'honours')
        self.clean()

    def test_complete_enquiry_path(self):
        a=self.app
        a.multiselect(key='candidate_fit_interests').set_value([TOPICS[0]]).run()
        a.selectbox(key='candidate_fit_degree').select('research_masters').run()
        next(b for b in a.button if b.label=='Next →').click().run()
        a.selectbox(key='candidate_fit_cfd').select('project').run()
        a.multiselect(key='candidate_fit_solvers').set_value([SOLVERS[1]]).run()
        a.selectbox(key='candidate_fit_coding').select('basic').run()
        a.selectbox(key='candidate_fit_ai').select('basic').run()
        next(b for b in a.button if b.label=='Next →').click().run()
        a.selectbox(key='candidate_fit_gpa_basis').select('percentage').run()
        a.number_input(key='candidate_fit_gpa_value').set_value(88.5).run()
        a.number_input(key='candidate_fit_papers').set_value(2).run()
        a.selectbox(key='candidate_fit_english').select('certificate').run()
        self.clean()
        self.assertEqual(sum(c.met for c in fit_checks(a.session_state['candidate']['fit'])),8)
        self.assertTrue(any('preferred starting profile' in x.value for x in a.success))

    def test_answers_survive_step_navigation(self):
        a=self.app
        a.selectbox(key='candidate_fit_degree').select('honours').run()
        a.radio(key='fit_step').set_value(1).run()
        a.selectbox(key='candidate_fit_coding').select('project').run()
        a.radio(key='fit_step').set_value(0).run()
        self.assertEqual(a.selectbox(key='candidate_fit_degree').value,'honours')
        a.radio(key='fit_step').set_value(1).run()
        self.assertEqual(a.selectbox(key='candidate_fit_coding').value,'project')
        self.clean()

    def test_scholarship_selection_survives_area_navigation(self):
        self.select_stage('scholarship')
        a=self.app
        a.selectbox(key='candidate_scholar_grades').select('strong').run()
        a.radio(key='scholar_area').set_value('project').run()
        a.selectbox(key='candidate_scholar_impact').select('3').run()
        a.radio(key='scholar_area').set_value('academic').run()
        self.assertEqual(a.selectbox(key='candidate_scholar_grades').value,'strong')
        self.assertEqual(a.session_state['candidate']['scholarship']['impact'],'3')
        self.clean()

    def test_reset_clears_both_stages(self):
        a=self.app
        a.selectbox(key='candidate_fit_degree').select('honours').run()
        self.select_stage('scholarship')
        a.selectbox(key='candidate_scholar_grades').select('strong').run()
        next(b for b in a.button if b.label=='Start fresh').click().run()
        self.assertEqual(a.session_state['candidate'],new_candidate())
        self.assertIsNone(a.session_state['selected_stage'])
        self.clean()

    def test_all_original_scholarship_questions_are_available_one_area_at_a_time(self):
        from compass.content import QUESTIONS
        self.select_stage('scholarship')
        a=self.app
        seen=set()
        for area in ('academic','skills','project','team'):
            a.radio(key='scholar_area').set_value(area).run()
            keys={s.key.removeprefix('candidate_scholar_') for s in a.selectbox if s.key.startswith('candidate_scholar_')}
            self.assertEqual(keys,{q.id for q in QUESTIONS if q.area==area})
            seen.update(keys)
        self.assertEqual(len(seen),21)
        self.clean()

    def test_next_and_previous_scholarship_area_buttons(self):
        self.select_stage('scholarship')
        a=self.app
        a.selectbox(key='candidate_scholar_qualification').select('4').run()
        a.button(key='scholar_next').click().run()
        self.assertEqual(a.session_state['scholar_area'],'skills')
        a.button(key='scholar_previous').click().run()
        self.assertEqual(a.selectbox(key='candidate_scholar_qualification').value,'4')
        self.clean()

    def test_switching_cards_keeps_answers_in_both_workspaces(self):
        a=self.app
        a.selectbox(key='candidate_fit_degree').select('honours').run()
        self.select_stage('scholarship')
        a.selectbox(key='candidate_scholar_grades').select('strong').run()
        self.select_stage('about')
        self.select_stage('fit')
        self.assertEqual(a.selectbox(key='candidate_fit_degree').value,'honours')
        self.select_stage('scholarship')
        self.assertEqual(a.selectbox(key='candidate_scholar_grades').value,'strong')
        self.clean()

    def test_live_update_keeps_enquiry_details_without_inventing_scholarship_answers(self):
        legacy=new_candidate()
        legacy['fit']['degree']='research_masters'
        legacy['scholarship']={'academic':'outstanding','skills':'strong','project':'working','team':'developing'}
        self.app.session_state['candidate']=legacy
        self.app.run()
        self.assertEqual(self.app.session_state['candidate']['fit']['degree'],'research_masters')
        self.assertEqual(self.app.session_state['candidate']['scholarship'],new_candidate()['scholarship'])
        self.clean()

    def test_publication_label_and_no_grs_contact_prompt(self):
        a=self.app
        a.radio(key='fit_step').set_value(2).run()
        self.assertEqual(a.number_input(key='candidate_fit_papers').label,'Number of published journal papers')
        a.selectbox(key='candidate_fit_gpa_basis').select('other').run()
        text=' '.join(str(x.value) for kind in ('markdown','caption','info') for x in a.get(kind))
        self.assertNotRegex(text,r'(?i)\b(?:ask|contact|email)\s+(?:the\s+)?GRS\b')
        self.assertIn('JCU website',text)
        self.clean()

    def test_nonpercentage_scale_does_not_reuse_a_stale_percentage(self):
        a=self.app
        a.radio(key='fit_step').set_value(2).run()
        a.selectbox(key='candidate_fit_gpa_basis').select('percentage').run()
        a.number_input(key='candidate_fit_gpa_value').set_value(90.0).run()
        a.selectbox(key='candidate_fit_gpa_basis').select('other').run()
        check=next(c for c in fit_checks(a.session_state['candidate']['fit']) if c.id=='grades')
        self.assertIsNone(check.strength)
        self.clean()

if __name__=='__main__': unittest.main()
