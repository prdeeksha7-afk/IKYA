import unittest
import json
from app import app
from database import get_db

class IkyaScholarsTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_homepage(self):
        res = self.app.get('/')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'IKYA SCHOLARS', res.data)
        self.assertIn(b'One Platform. 200+ Scholarships.', res.data)

    def test_scholarships_count(self):
        res = self.app.get('/api/scholarships')
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data['success'])
        self.assertGreaterEqual(data['count'], 200, f"Expected at least 200 scholarships, found {data['count']}")
        print(f"Verified scholarships count: {data['count']}")

    def test_featured_scholarships(self):
        res = self.app.get('/api/scholarships/featured')
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data['success'])
        self.assertGreaterEqual(data['stats']['total_scholarships'], 200)
        self.assertGreater(len(data['featured']), 0)
        self.assertGreater(len(data['upcoming_deadlines']), 0)
        print("Verified featured & upcoming endpoints.")

    def test_eligibility_matching_engine(self):
        payload = {
            "name": "Deeksha",
            "gender": "Female",
            "state": "Karnataka",
            "domicile_state": "Karnataka",
            "education_level": "Engineering",
            "course": "B.Tech in Computer Science",
            "annual_income": 180000,
            "income_cert_available": "Yes",
            "category": "OBC",
            "minority_status": "No",
            "disability_status": "No",
            "score_type": "Percentage",
            "academic_score": 85.0,
            "is_defence_related": 0
        }
        res = self.app.post('/api/eligibility/check', data=json.dumps(payload), content_type='application/json')
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data['success'])
        results = data['results']
        
        self.assertGreater(results['stats']['eligible_count'], 0)
        self.assertGreater(results['stats']['potential_count'], 0)
        self.assertGreater(results['stats']['not_eligible_count'], 0)
        
        print(f"Matching Results:")
        print(f"  • Eligible: {results['stats']['eligible_count']}")
        print(f"  • Potentially Eligible: {results['stats']['potential_count']}")
        print(f"  • Ineligible: {results['stats']['not_eligible_count']}")
        
        # Verify an ineligible reason structure
        first_ineligible = results['not_eligible'][0]
        self.assertIn('match_reasons', first_ineligible)
        self.assertGreater(len(first_ineligible['match_reasons']), 0)
        print(f"  Sample Ineligibility Reason: {first_ineligible['match_reasons'][0]}")

    def test_defence_matching(self):
        payload = {
            "name": "Vikram Singh",
            "gender": "Male",
            "state": "Punjab",
            "domicile_state": "Punjab",
            "education_level": "Undergraduate",
            "course": "B.Tech",
            "annual_income": 350000,
            "category": "General",
            "score_type": "Percentage",
            "academic_score": 78.0,
            "is_defence_related": 1,
            "defence_service": "Indian Army",
            "defence_relationship": "Son",
            "defence_status": "Ex-serviceman"
        }
        res = self.app.post('/api/eligibility/check', data=json.dumps(payload), content_type='application/json')
        data = json.loads(res.data)
        eligible_names = [s['name'] for s in data['results']['eligible']]
        potential_names = [s['name'] for s in data['results']['potentially_eligible']]
        
        # Should qualify for Prime Minister's Scholarship Scheme (PMSS)
        pmss_match = any("Prime Minister's Scholarship Scheme" in name for name in eligible_names + potential_names)
        self.assertTrue(pmss_match, "Defence candidate should qualify for PMSS")
        print("Verified Defence welfare scheme eligibility matching.")

    def test_auth_and_otp_flow(self):
        # 1. Login with demo student
        login_res = self.app.post('/api/auth/login', data=json.dumps({
            "mobile": "9876543210",
            "password": "Student@123"
        }), content_type='application/json')
        self.assertEqual(login_res.status_code, 200)
        login_data = json.loads(login_res.data)
        self.assertTrue(login_data['otp_sent'])
        dev_otp = login_data['dev_otp']
        self.assertIsNotNone(dev_otp)
        
        # 2. Verify login OTP
        verify_res = self.app.post('/api/auth/verify-login-otp', data=json.dumps({
            "mobile": "9876543210",
            "otp": dev_otp
        }), content_type='application/json')
        self.assertEqual(verify_res.status_code, 200)
        verify_data = json.loads(verify_res.data)
        self.assertTrue(verify_data['success'])
        print(f"Verified Auth & OTP Flow. User: {verify_data['user']['name']}")

if __name__ == '__main__':
    unittest.main()
