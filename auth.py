import hashlib
import os
import secrets
import datetime
import requests
from config import Config
from database import get_db

def hash_password(password: str) -> str:
    """Hash password using PBKDF2 with SHA-256 and unique salt."""
    salt = secrets.token_hex(16)
    key = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
    return f"{salt}:{key.hex()}"

def verify_password(stored_password: str, provided_password: str) -> bool:
    """Verify password against stored salt and hash."""
    try:
        salt, key_hex = stored_password.split(':')
        new_key = hashlib.pbkdf2_hmac('sha256', provided_password.encode('utf-8'), salt.encode('utf-8'), 100000)
        return secrets.compare_digest(key_hex, new_key.hex())
    except Exception:
        return False

def generate_otp() -> str:
    """Generate a genuine 6-digit numeric OTP."""
    return f"{secrets.randbelow(900000) + 100000}"

def normalize_mobile(mobile: str) -> str:
    """Extract clean 10-digit Indian mobile number."""
    digits = ''.join(ch for ch in str(mobile or '') if ch.isdigit())
    if len(digits) == 12 and digits.startswith('91'):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith('0'):
        digits = digits[1:]
    return digits

def send_sms_otp(mobile: str, otp: str, purpose: str = 'verification') -> dict:
    """
    Sends genuine SMS OTP via configured SMS Gateway (Fast2SMS / Twilio / MSG91).
    Falls back to demo/mock mode when no live gateway credentials are configured.
    """
    clean_mobile = normalize_mobile(mobile)
    message = f"Your IKYA SCHOLARS verification OTP is {otp}. Valid for 10 minutes. Do not share this OTP with anyone."
    
    # Auto-detect configured real SMS gateway even if SMS_PROVIDER wasn't explicitly changed
    provider = (Config.SMS_PROVIDER or 'mock').strip().lower()
    if provider == 'mock':
        if Config.FAST2SMS_API_KEY:
            provider = 'fast2sms'
        elif Config.TWILIO_ACCOUNT_SID and Config.TWILIO_AUTH_TOKEN and Config.TWILIO_PHONE_NUMBER:
            provider = 'twilio'
        elif Config.MSG91_AUTH_KEY:
            provider = 'msg91'
    
    # 1. Fast2SMS Integration (Popular Indian SMS Gateway)
    if provider == 'fast2sms' and Config.FAST2SMS_API_KEY:
        try:
            url = "https://www.fast2sms.com/dev/bulkV2"
            route = (getattr(Config, 'FAST2SMS_ROUTE', 'q') or 'q').lower()
            if route == 'otp':
                payload = {
                    "variables_values": otp,
                    "route": "otp",
                    "numbers": clean_mobile
                }
            else:
                payload = {
                    "message": message,
                    "language": "english",
                    "route": "q",
                    "numbers": clean_mobile
                }
            headers = {
                'authorization': Config.FAST2SMS_API_KEY,
                'Content-Type': "application/x-www-form-urlencoded"
            }
            resp = requests.post(url, data=payload, headers=headers, timeout=8)
            data = resp.json()
            if data.get("return"):
                return {
                    "success": True,
                    "message": f"SMS OTP sent to +91-{clean_mobile}",
                    "otp_sent": True,
                    "sms_mode": "live"
                }
            else:
                return {"success": False, "message": f"Fast2SMS error: {data.get('message', 'Failed to send SMS')}"}
        except Exception as e:
            return {"success": False, "message": f"SMS gateway error: {str(e)}"}
            
    # 2. Twilio Integration
    elif provider == 'twilio' and Config.TWILIO_ACCOUNT_SID and Config.TWILIO_AUTH_TOKEN:
        try:
            url = f"https://api.twilio.com/2010-04-01/Accounts/{Config.TWILIO_ACCOUNT_SID}/Messages.json"
            formatted_mobile = mobile if str(mobile).startswith('+') else f"+91{clean_mobile}"
            data = {
                "From": Config.TWILIO_PHONE_NUMBER,
                "To": formatted_mobile,
                "Body": message
            }
            resp = requests.post(url, data=data, auth=(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN), timeout=8)
            if resp.status_code in [200, 201]:
                return {
                    "success": True,
                    "message": f"SMS OTP sent to {formatted_mobile}",
                    "otp_sent": True,
                    "sms_mode": "live"
                }
            else:
                return {"success": False, "message": f"Twilio error: {resp.text}"}
        except Exception as e:
            return {"success": False, "message": f"Twilio gateway error: {str(e)}"}
            
    # 3. MSG91 Integration
    elif provider == 'msg91' and Config.MSG91_AUTH_KEY:
        try:
            url = f"https://api.msg91.com/api/v5/otp?template_id={Config.MSG91_TEMPLATE_ID}&mobile=91{clean_mobile}&authkey={Config.MSG91_AUTH_KEY}&otp={otp}"
            resp = requests.get(url, timeout=8)
            data = resp.json() if resp.headers.get('content-type', '').startswith('application/json') else {}
            if resp.status_code == 200 and data.get('type', 'success') != 'error':
                return {
                    "success": True,
                    "message": f"SMS OTP sent to +91-{clean_mobile}",
                    "otp_sent": True,
                    "sms_mode": "live"
                }
            return {"success": False, "message": f"MSG91 error: {data.get('message', resp.text)}"}
        except Exception as e:
            return {"success": False, "message": f"MSG91 error: {str(e)}"}
            
    # 4. Mock / Local Mode (when no SMS Gateway API key is set)
    print(f"\n=======================================================")
    print(f" [IKYA SCHOLARS SMS GATEWAY - DEMO MODE (NO API KEY)] ")
    print(f" To: +91-{clean_mobile}")
    print(f" Purpose: {purpose.upper()}")
    print(f" OTP CODE: [ {otp} ]")
    print(f" Message: {message}")
    print(f" Timestamp: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"=======================================================\n")
    
    return {
        "success": True,
        "message": f"OTP generated for +91-{clean_mobile} (Demo SMS mode: configure FAST2SMS_API_KEY / TWILIO in .env for real phone SMS delivery).",
        "otp_sent": True,
        "sms_mode": "mock",
        "dev_otp": otp
    }

def create_and_send_otp(mobile: str, purpose: str) -> dict:
    """Store generated OTP in database and dispatch via SMS."""
    clean_mobile = normalize_mobile(mobile)
    otp = generate_otp()
    expires_at = datetime.datetime.now() + datetime.timedelta(minutes=10)
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Invalidate previous unverified OTPs for this mobile & purpose
    cursor.execute("""
        UPDATE otp_verifications SET verified = 2 
        WHERE mobile = ? AND purpose = ? AND verified = 0
    """, (clean_mobile, purpose))
    
    # Insert new OTP
    cursor.execute("""
        INSERT INTO otp_verifications (mobile, otp_code, purpose, expires_at, verified)
        VALUES (?, ?, ?, ?, 0)
    """, (clean_mobile, otp, purpose, expires_at.strftime("%Y-%m-%d %H:%M:%S")))
    
    conn.commit()
    conn.close()
    
    sms_res = send_sms_otp(clean_mobile, otp, purpose)
    return sms_res

def verify_otp_code(mobile: str, otp: str, purpose: str) -> bool:
    """Verify an OTP for given mobile and purpose."""
    clean_mobile = normalize_mobile(mobile)
    clean_otp = str(otp or '').strip()
    if not clean_otp:
        return False
    conn = get_db()
    cursor = conn.cursor()
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute("""
        SELECT id FROM otp_verifications
        WHERE mobile = ? AND otp_code = ? AND purpose = ? AND verified = 0 AND expires_at >= ?
        ORDER BY id DESC LIMIT 1
    """, (clean_mobile, clean_otp, purpose, now_str))
    
    row = cursor.fetchone()
    if row:
        cursor.execute("UPDATE otp_verifications SET verified = 1 WHERE id = ?", (row['id'],))
        conn.commit()
        conn.close()
        return True
        
    conn.close()
    return False

def seed_default_users():
    """Ensure default student and administrator accounts exist."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Default Admin
    cursor.execute("SELECT id FROM users WHERE mobile = '9999999999'")
    if not cursor.fetchone():
        pwd_hash = hash_password("Admin@123")
        cursor.execute("""
            INSERT INTO users (mobile, password_hash, name, role)
            VALUES ('9999999999', ?, 'IKYA Administrator', 'admin')
        """, (pwd_hash,))
        
    # Default Student
    cursor.execute("SELECT id FROM users WHERE mobile = '9876543210'")
    if not cursor.fetchone():
        pwd_hash = hash_password("Student@123")
        cursor.execute("""
            INSERT INTO users (mobile, password_hash, name, role)
            VALUES ('9876543210', ?, 'Aditi Sharma', 'student')
        """, (pwd_hash,))
        user_id = cursor.lastrowid
        
        # Seed student profile for Aditi Sharma
        cursor.execute("""
            INSERT INTO student_profiles (
                user_id, dob, age, gender, state, district, domicile_state,
                qualification, education_level, course, year_of_study,
                institution_name, institution_type, annual_income, income_cert_available,
                financial_background, category, minority_status, disability_status,
                special_category, score_type, academic_score, normalized_percentage,
                previous_marks, backlogs, is_defence_related, sports_achievement
            ) VALUES (
                ?, '2004-05-14', 21, 'Female', 'Karnataka', 'Bengaluru Urban', 'Karnataka',
                'PUC / 12th Passed', 'Undergraduate', 'B.Tech in Computer Science', '3rd Year',
                'RV College of Engineering', 'Private', 180000, 'Yes',
                'Low Income', 'OBC', 'No', 'No',
                'None', 'CGPA', 8.9, 84.55,
                '8.9 CGPA (Semester 4)', 0, 0, 'State Level Badminton'
            )
        """, (user_id,))
        
        # Seed initial notification for student
        cursor.execute("""
            INSERT INTO notifications (user_id, title, message, type, link)
            VALUES (?, 'Welcome to IKYA SCHOLARS!', 'Complete your eligibility check to discover scholarships matched to your profile.', 'success', '#eligibility')
        """, (user_id,))
        
    conn.commit()
    conn.close()

if __name__ == '__main__':
    seed_default_users()
    print("Default accounts initialized: Admin (9999999999) & Student (9876543210)")
