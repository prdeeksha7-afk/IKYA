import unittest
import json
import re
from bs4 import BeautifulSoup
from app import app

class EligibilityButtonTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_html_form_and_button_structure(self):
        """1. Verify HTML form, input attributes, and button event wiring."""
        res = self.app.get('/')
        self.assertEqual(res.status_code, 200)
        html = res.data.decode('utf-8')
        
        soup = BeautifulSoup(html, 'html.parser')
        
        # Check form exists with novalidate and onsubmit
        form = soup.find('form', id='eligibility-wizard-form')
        self.assertIsNotNone(form, "eligibility-wizard-form must exist")
        self.assertTrue(form.has_attr('novalidate'), "Form must have 'novalidate' to prevent hidden field validation blocks")
        self.assertIn("submitEligibilityChecker", form.get('onsubmit', ''))
        
        # Check primary button on step 5
        btn_submit = soup.find('button', id='btn-submit-eligibility')
        self.assertIsNotNone(btn_submit, "btn-submit-eligibility must exist")
        self.assertEqual(btn_submit.get('type'), 'button', "Button type should be 'button' to avoid native browser submit aborts")
        self.assertIn("submitEligibilityChecker", btn_submit.get('onclick', ''))
        self.assertIn("check-eligibility-btn", btn_submit.get('class', []))
        self.assertIn("Check Eligibility", btn_submit.get_text())
        
        # Check quick check button at top of wizard
        btn_quick = soup.find('button', id='btn-check-eligibility')
        self.assertIsNotNone(btn_quick, "btn-check-eligibility must exist in wizard header")
        self.assertIn("submitEligibilityChecker", btn_quick.get('onclick', ''))
        
        # Check key form fields have both id and name
        essential_fields = [
            ('el-name', 'name'),
            ('el-state', 'state'),
            ('el-level', 'education_level'),
            ('el-course', 'course'),
            ('el-income', 'annual_income'),
            ('el-category', 'category'),
            ('el-score', 'academic_score')
        ]
        for field_id, field_name in essential_fields:
            field = soup.find(id=field_id)
            self.assertIsNotNone(field, f"Field with id '{field_id}' must exist")
            self.assertEqual(field.get('name'), field_name, f"Field '{field_id}' should have name='{field_name}'")
            
        print("PASS: HTML structure, attributes, and button event bindings verified.")

    def test_javascript_event_handling_integrity(self):
        """2. Verify JavaScript app.js event handling and data gathering."""
        with open('static/js/app.js', 'r', encoding='utf-8') as f:
            js = f.read()
            
        # Verify submitEligibilityChecker definition
        self.assertIn("async function submitEligibilityChecker", js)
        self.assertIn("event.preventDefault()", js)
        self.assertIn("fetch('/api/eligibility/check'", js)
        self.assertIn("renderEligibilityResults", js)
        
        # Verify field extractions
        self.assertIn("annual_income", js)
        self.assertIn("academic_score", js)
        self.assertIn("education_level", js)
        self.assertIn("course", js)
        self.assertIn("category", js)
        self.assertIn("state", js)
        
        # Verify DOMContentLoaded bindings
        self.assertIn("btn-submit-eligibility", js)
        self.assertIn("check-eligibility-btn", js)
        
        print("PASS: JavaScript event handling and data extraction integrity verified.")

    def test_backend_submission_and_results(self):
        """3 & 4. Verify backend processes details and returns 3-section results."""
        profiles = [
            {
                "label": "Engineering Student (Karnataka, OBC, 82% marks, 2 Lakh income)",
                "data": {
                    "name": "Aditi Sharma",
                    "gender": "Female",
                    "state": "Karnataka",
                    "domicile_state": "Karnataka",
                    "education_level": "Engineering",
                    "course": "B.Tech in Computer Science",
                    "annual_income": 200000,
                    "category": "OBC",
                    "score_type": "Percentage",
                    "academic_score": 82.0
                }
            },
            {
                "label": "String formatted income with commas and symbols",
                "data": {
                    "name": "Karthik R",
                    "gender": "Male",
                    "state": "Karnataka",
                    "education_level": "Undergraduate",
                    "course": "B.Com",
                    "income": "2,50,000",
                    "marks": "78.5%",
                    "category": "General"
                }
            },
            {
                "label": "Defence Dependent (Punjab, Army, 85% marks)",
                "data": {
                    "name": "Harpreet Singh",
                    "gender": "Male",
                    "state": "Punjab",
                    "education_level": "Engineering",
                    "course": "B.Tech Mechanical",
                    "annual_income": 400000,
                    "category": "General",
                    "academic_score": 85.0,
                    "is_defence_related": 1,
                    "defence_service": "Indian Army",
                    "defence_relationship": "Son",
                    "defence_status": "Ex-serviceman"
                }
            }
        ]
        
        for p in profiles:
            res = self.app.post('/api/eligibility/check', json=p['data'])
            self.assertEqual(res.status_code, 200, f"Failed for {p['label']}")
            body = res.get_json()
            self.assertTrue(body['success'])
            self.assertIn('student', body)
            self.assertIn('results', body)
            
            results = body['results']
            stats = results['stats']
            self.assertIn('eligible', results)
            self.assertIn('potentially_eligible', results)
            self.assertIn('not_eligible', results)
            
            # Ensure non-empty categories
            self.assertGreater(stats['eligible_count'], 0, f"Expected eligible schemes for {p['label']}")
            self.assertGreater(stats['not_eligible_count'], 0, f"Expected ineligible schemes for {p['label']}")
            
            # Verify ineligible reasons are detailed
            for inel in results['not_eligible'][:3]:
                self.assertGreater(len(inel['match_reasons']), 0)
                self.assertTrue(any(len(r) > 10 for r in inel['match_reasons']))
                
            print(f"PASS: {p['label']} -> {stats['eligible_count']} Eligible, {stats['potential_count']} Potential, {stats['not_eligible_count']} Ineligible.")

if __name__ == '__main__':
    unittest.main()
