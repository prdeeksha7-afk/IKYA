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
        # 1. Login directly with Name and Password (NO OTP on login)
        login_res = self.app.post('/api/auth/login', data=json.dumps({
            "name": "Aditi Sharma",
            "password": "Student@123"
        }), content_type='application/json')
        self.assertEqual(login_res.status_code, 200)
        login_data = json.loads(login_res.data)
        self.assertTrue(login_data['success'])
        self.assertNotIn('otp_sent', login_data)
        self.assertEqual(login_data['user']['name'], 'Aditi Sharma')
        
        # 2. Registration requires OTP and gives clear message on wrong OTP
        reg_mobile = "9123456789"
        otp_res = self.app.post('/api/auth/register-otp', data=json.dumps({
            "name": "Test Register User",
            "mobile": reg_mobile,
            "password": "TestPass@123"
        }), content_type='application/json')
        self.assertEqual(otp_res.status_code, 200)
        otp_data = json.loads(otp_res.data)
        self.assertTrue(otp_data['success'])
        
        # Wrong OTP check
        bad_verify = self.app.post('/api/auth/verify-register-otp', data=json.dumps({
            "name": "Test Register User",
            "mobile": reg_mobile,
            "password": "TestPass@123",
            "otp": "000000"
        }), content_type='application/json')
        self.assertEqual(bad_verify.status_code, 400)
        bad_data = json.loads(bad_verify.data)
        self.assertFalse(bad_data['success'])
        self.assertIn('wrong', bad_data['message'].lower())
        
        # Clean up OTP rows for test mobile
        conn = get_db()
        conn.execute("DELETE FROM otp_verifications WHERE mobile = ?", (reg_mobile,))
        conn.commit()
        conn.close()
        print("Verified Name+Password Login (no OTP) and Registration OTP validation.")

    def test_full_registration_login_and_ui_corrections(self):
        # 1. Helpline phone removed, email support kept
        home_html = self.app.get('/').data.decode('utf-8')
        self.assertNotIn('1800-425-IKYA', home_html)
        self.assertNotIn('Student Helpline', home_html)
        self.assertIn('support@ikyascholars.org', home_html)

        # 2. JS checks: OTP input must not be auto-filled, Login uses Name + Password
        with open('static/js/app.js', 'r', encoding='utf-8') as f:
            js = f.read()
        self.assertIn('id="auth-otp-input"', js)
        self.assertNotIn('value="${devOtp', js)
        self.assertIn('id="auth-login-name"', js)
        self.assertIn('id="auth-login-password"', js)

        # 3. Full Register -> Wrong OTP -> Correct OTP -> Direct Name+Password Login
        mobile = "9111222333"
        conn = get_db()
        conn.execute("DELETE FROM users WHERE mobile = ?", (mobile,))
        conn.execute("DELETE FROM otp_verifications WHERE mobile = ?", (mobile,))
        conn.commit()
        conn.close()

        otp_res = self.app.post('/api/auth/register-otp', json={
            "name": "Rohan Kumar",
            "mobile": mobile,
            "password": "MyPass@123"
        }).get_json()
        self.assertTrue(otp_res['success'])
        otp = otp_res['dev_otp']

        # Wrong OTP returns exact message
        bad = self.app.post('/api/auth/verify-register-otp', json={
            "name": "Rohan Kumar",
            "mobile": mobile,
            "password": "MyPass@123",
            "otp": "999999"
        })
        self.assertEqual(bad.status_code, 400)
        self.assertIn('OTP is wrong', bad.get_json()['message'])

        # Correct OTP creates account
        ok = self.app.post('/api/auth/verify-register-otp', json={
            "name": "Rohan Kumar",
            "mobile": mobile,
            "password": "MyPass@123",
            "otp": otp
        })
        self.assertEqual(ok.status_code, 200)
        self.assertTrue(ok.get_json()['success'])

        # Logout & login directly with Name + Password (no OTP)
        self.app.post('/api/auth/logout')
        login = self.app.post('/api/auth/login', json={
            "name": "Rohan Kumar",
            "password": "MyPass@123"
        })
        self.assertEqual(login.status_code, 200)
        login_json = login.get_json()
        self.assertTrue(login_json['success'])
        self.assertNotIn('otp_sent', login_json)
        self.assertEqual(login_json['user']['name'], 'Rohan Kumar')

        # Clean up test user
        conn = get_db()
        conn.execute("DELETE FROM users WHERE mobile = ?", (mobile,))
        conn.execute("DELETE FROM otp_verifications WHERE mobile = ?", (mobile,))
        conn.commit()
        conn.close()
        print("Verified helpline removal, manual OTP, wrong OTP prompt, and direct Name+Password login.")

if __name__ == '__main__':
    unittest.main()
