"""Checks for the personal enquiry journey and the separate scholarship stage."""
from pathlib import Path
import unittest
from streamlit.testing.v1 import AppTest
from compass.candidate import TOPICS, SOLVERS, fit_checks, new_candidate

APP=Path(__file__).resolve().parents[1]/'streamlit_app.py'

class AppTests(unittest.TestCase):
    def setUp(self):
        self.app=AppTest.from_file(str(APP),default_timeout=20).run()

    def clean(self):
        self.assertEqual(len(self.app.exception),0,str(self.app.exception))

    def test_only_two_main_tabs_and_no_sidebar_form(self):
        self.clean()
        self.assertEqual([t.label for t in self.app.tabs],['1 · PhD with me','2 · Scholarship preparation'])
        self.assertEqual(len(self.app.sidebar.selectbox),0)
        self.assertEqual(len(self.app.selectbox),2)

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
        a=self.app
        a.selectbox(key='candidate_scholar_academic').select('strong').run()
        a.radio(key='scholar_area').set_value('project').run()
        a.selectbox(key='candidate_scholar_project').select('working').run()
        a.radio(key='scholar_area').set_value('academic').run()
        self.assertEqual(a.selectbox(key='candidate_scholar_academic').value,'strong')
        self.assertEqual(a.session_state['candidate']['scholarship']['project'],'working')
        self.clean()

    def test_reset_clears_both_stages(self):
        a=self.app
        a.selectbox(key='candidate_fit_degree').select('honours').run()
        a.selectbox(key='candidate_scholar_academic').select('strong').run()
        next(b for b in a.button if b.label=='Start fresh').click().run()
        self.assertEqual(a.session_state['candidate'],new_candidate())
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
