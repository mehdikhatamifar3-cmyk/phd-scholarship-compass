"""App-level checks for navigation, selection retention and reset."""

from pathlib import Path
import unittest
from streamlit.testing.v1 import AppTest

APP=Path(__file__).resolve().parents[1]/'streamlit_app.py'

class AppTests(unittest.TestCase):
    def setUp(self):
        self.app=AppTest.from_file(str(APP), default_timeout=20).run()

    def assert_clean(self):
        self.assertEqual(len(self.app.exception),0, str(self.app.exception))

    def test_initial_app_and_example_profile(self):
        self.assert_clean()
        next(b for b in self.app.button if b.label=='Try example').click().run()
        self.assert_clean()
        self.assertEqual(self.app.session_state['answers']['grades'],'strong')
        self.assertEqual(self.app.session_state['context']['discipline'],'Engineering and technology')

    def test_navigation_retains_answers_after_widgets_disappear(self):
        self.app.selectbox(key='q_qualification').select('3').run()
        self.app.selectbox(key='q_grades').select('strong').run()
        next(b for b in self.app.button if b.label=='Next area →').click().run()
        self.assertEqual(self.app.session_state['active_area'],'skills')
        self.app.selectbox(key='q_writing').select('4').run()
        next(b for b in self.app.button if b.label=='Previous area' or b.label=='← Previous area').click().run()
        self.assert_clean()
        self.assertEqual(self.app.selectbox(key='q_grades').value,'strong')
        self.assertEqual(self.app.session_state['answers']['writing'],'4')

    def test_reset_clears_profile_and_keeps_app_working(self):
        next(b for b in self.app.button if b.label=='Try example').click().run()
        next(b for b in self.app.button if b.label=='Start fresh').click().run()
        self.assert_clean()
        self.assertTrue(all(v=='unknown' for v in self.app.session_state['answers'].values()))

if __name__=='__main__':
    unittest.main()
