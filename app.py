import os
import re
import json
import uuid
import datetime
from functools import wraps
from flask import Flask, request, jsonify, render_template, send_from_directory, session, redirect, url_for
from werkzeug.utils import secure_filename

from config import Config
from database import get_db, init_db
from auth import (
    hash_password, verify_password, create_and_send_otp, 
    verify_otp_code, seed_default_users, normalize_mobile
)
from matcher import match_all_scholarships, normalize_score

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config.from_object(Config)

# Ensure folders exist
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

# -------------------------------------------------------------
# AUTHENTICATION HELPERS & DECORATORS
# -------------------------------------------------------------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'success': False, 'message': 'Authentication required. Please login.'}), 401
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            return jsonify({'success': False, 'message': 'Administrator access required.'}), 403
        return f(*args, **kwargs)
    return decorated_function

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

# -------------------------------------------------------------
# MAIN APP ROUTE (SERVES MODERN SPA)
# -------------------------------------------------------------
@app.route('/')
def index():
    return render_template('index.html')

# -------------------------------------------------------------
# 1. AUTHENTICATION ENDPOINTS
# -------------------------------------------------------------
@app.route('/api/auth/register-otp', methods=['POST'])
def register_otp():
    data = request.get_json() or {}
    mobile = normalize_mobile(data.get('mobile', '').strip())
    name = data.get('name', '').strip()
    password = data.get('password', '').strip()
    
    if not mobile or len(mobile) != 10 or not mobile.isdigit():
        return jsonify({'success': False, 'message': 'Please enter a valid 10-digit mobile number.'}), 400
        
    if not name or len(name) < 2:
        return jsonify({'success': False, 'message': 'Please enter your full name.'}), 400
        
    if not password or len(password) < 6:
        return jsonify({'success': False, 'message': 'Password must be at least 6 characters long.'}), 400
        
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE mobile = ?", (mobile,))
    if cursor.fetchone():
        conn.close()
        return jsonify({'success': False, 'message': 'This mobile number is already registered. Please login.'}), 400
    conn.close()
    
    # Send OTP
    res = create_and_send_otp(mobile, 'register')
    if not res.get('success'):
        return jsonify({'success': False, 'message': res.get('message', 'Failed to send SMS OTP. Please try again.')}), 500
        
    return jsonify({
        'success': True,
        'mobile': mobile,
        'sms_mode': res.get('sms_mode', 'mock'),
        'message': res.get('message', f'Verification OTP sent to +91 {mobile}.'),
        'dev_otp': res.get('dev_otp')
    })

@app.route('/api/auth/resend-otp', methods=['POST'])
def resend_otp():
    data = request.get_json() or {}
    mobile = normalize_mobile(data.get('mobile', '').strip())
    purpose = (data.get('purpose', 'register') or 'register').strip()
    
    if not mobile or len(mobile) != 10 or not mobile.isdigit():
        return jsonify({'success': False, 'message': 'Invalid 10-digit mobile number.'}), 400
        
    res = create_and_send_otp(mobile, purpose)
    if not res.get('success'):
        return jsonify({'success': False, 'message': res.get('message', 'Failed to resend SMS OTP.')}), 500
        
    return jsonify({
        'success': True,
        'mobile': mobile,
        'sms_mode': res.get('sms_mode', 'mock'),
        'message': res.get('message', f'New OTP sent to +91 {mobile}.'),
        'dev_otp': res.get('dev_otp')
    })

@app.route('/api/auth/verify-register-otp', methods=['POST'])
def verify_register_otp():
    data = request.get_json() or {}
    mobile = normalize_mobile(data.get('mobile', '').strip())
    name = data.get('name', '').strip()
    password = data.get('password', '').strip()
    otp = str(data.get('otp', '') or '').strip()
    
    if not otp or not verify_otp_code(mobile, otp, 'register'):
        return jsonify({'success': False, 'message': 'OTP is wrong. Please fill the correct one.'}), 400
        
    pwd_hash = hash_password(password)
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO users (mobile, password_hash, name, role)
            VALUES (?, ?, ?, 'student')
        """, (mobile, pwd_hash, name))
        user_id = cursor.lastrowid
        
        # Create empty student profile
        cursor.execute("INSERT INTO student_profiles (user_id) VALUES (?)", (user_id,))
        
        # Add welcome notification
        cursor.execute("""
            INSERT INTO notifications (user_id, title, message, type, link)
            VALUES (?, 'Account Created Successfully!', 'Welcome to IKYA SCHOLARS. Use the Eligibility Checker to explore 200+ scholarships matched for you.', 'success', '#eligibility')
        """, (user_id,))
        
        conn.commit()
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': f'Registration failed: {str(e)}'}), 500
        
    conn.close()
    
    # Set session
    session['user_id'] = user_id
    session['mobile'] = mobile
    session['name'] = name
    session['role'] = 'student'
    
    return jsonify({
        'success': True,
        'message': 'Account successfully created and verified!',
        'user': {
            'id': user_id,
            'mobile': mobile,
            'name': name,
            'role': 'student'
        }
    })

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    name = (data.get('name') or '').strip()
    mobile = normalize_mobile(data.get('mobile', '').strip()) if data.get('mobile') else ''
    password = (data.get('password') or '').strip()
    
    if (not name and not mobile) or not password:
        return jsonify({'success': False, 'message': 'Please enter your registered name and password.'}), 400
        
    conn = get_db()
    cursor = conn.cursor()
    candidates = []
    if name:
        cursor.execute(
            "SELECT id, mobile, password_hash, name, role FROM users WHERE LOWER(TRIM(name)) = LOWER(TRIM(?))",
            (name,)
        )
        candidates = cursor.fetchall()
        # Fallback: in case the user typed their mobile number in the name field
        if not candidates and name.isdigit():
            cursor.execute(
                "SELECT id, mobile, password_hash, name, role FROM users WHERE mobile = ?",
                (normalize_mobile(name),)
            )
            candidates = cursor.fetchall()
    elif mobile:
        cursor.execute(
            "SELECT id, mobile, password_hash, name, role FROM users WHERE mobile = ?",
            (mobile,)
        )
        candidates = cursor.fetchall()
        
    matched_user = None
    for row in candidates:
        if verify_password(row['password_hash'], password):
            matched_user = row
            break
            
    if not matched_user:
        conn.close()
        return jsonify({'success': False, 'message': 'Invalid name or password. Please check and try again.'}), 400
        
    cursor.execute("UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?", (matched_user['id'],))
    conn.commit()
    conn.close()
    
    # Direct portal login (OTP is required only during registration)
    session['user_id'] = matched_user['id']
    session['mobile'] = matched_user['mobile']
    session['name'] = matched_user['name']
    session['role'] = matched_user['role']
    
    return jsonify({
        'success': True,
        'message': f"Welcome back, {matched_user['name']}!",
        'user': {
            'id': matched_user['id'],
            'mobile': matched_user['mobile'],
            'name': matched_user['name'],
            'role': matched_user['role']
        }
    })

@app.route('/api/auth/verify-login-otp', methods=['POST'])
def verify_login_otp():
    data = request.get_json() or {}
    mobile = normalize_mobile(data.get('mobile', '').strip())
    otp = str(data.get('otp', '') or '').strip()
    
    if not otp or not verify_otp_code(mobile, otp, 'login'):
        return jsonify({'success': False, 'message': 'OTP is wrong. Please fill the correct one.'}), 400
        
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, mobile, name, role FROM users WHERE mobile = ?", (mobile,))
    user = cursor.fetchone()
    
    if not user:
        conn.close()
        return jsonify({'success': False, 'message': 'User not found.'}), 404
        
    cursor.execute("UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?", (user['id'],))
    conn.commit()
    conn.close()
    
    session['user_id'] = user['id']
    session['mobile'] = user['mobile']
    session['name'] = user['name']
    session['role'] = user['role']
    
    return jsonify({
        'success': True,
        'message': 'Login successful!',
        'user': {
            'id': user['id'],
            'mobile': user['mobile'],
            'name': user['name'],
            'role': user['role']
        }
    })

@app.route('/api/auth/forgot-password-otp', methods=['POST'])
def forgot_password_otp():
    data = request.get_json() or {}
    mobile = normalize_mobile(data.get('mobile', '').strip())
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE mobile = ?", (mobile,))
    user = cursor.fetchone()
    conn.close()
    
    if not user:
        return jsonify({'success': False, 'message': 'No registered account found with this mobile number.'}), 404
        
    res = create_and_send_otp(mobile, 'reset_password')
    if not res.get('success'):
        return jsonify({'success': False, 'message': res.get('message', 'Failed to send reset OTP.')}), 500
        
    return jsonify({
        'success': True,
        'mobile': mobile,
        'sms_mode': res.get('sms_mode', 'mock'),
        'message': res.get('message', f'Password reset OTP sent to +91 {mobile}.'),
        'dev_otp': res.get('dev_otp')
    })

@app.route('/api/auth/reset-password', methods=['POST'])
def reset_password():
    data = request.get_json() or {}
    mobile = normalize_mobile(data.get('mobile', '').strip())
    otp = str(data.get('otp', '') or '').strip()
    new_password = data.get('new_password', '').strip()
    
    if len(new_password) < 6:
        return jsonify({'success': False, 'message': 'New password must be at least 6 characters long.'}), 400
        
    if not otp or not verify_otp_code(mobile, otp, 'reset_password'):
        return jsonify({'success': False, 'message': 'OTP is wrong. Please fill the correct one.'}), 400
        
    pwd_hash = hash_password(new_password)
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET password_hash = ? WHERE mobile = ?", (pwd_hash, mobile))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Password has been successfully reset. Please login with your name and new password.'})

@app.route('/api/auth/me', methods=['GET'])
def get_current_user():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'authenticated': False})
        
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, mobile, name, role FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    
    if not user:
        session.clear()
        conn.close()
        return jsonify({'authenticated': False})
        
    # Fetch profile
    cursor.execute("SELECT * FROM student_profiles WHERE user_id = ?", (user_id,))
    profile_row = cursor.fetchone()
    profile = dict(profile_row) if profile_row else {}
    
    # Fetch unread notifications count
    cursor.execute("SELECT COUNT(*) FROM notifications WHERE user_id = ? AND is_read = 0", (user_id,))
    unread_count = cursor.fetchone()[0]
    
    conn.close()
    
    return jsonify({
        'authenticated': True,
        'user': {
            'id': user['id'],
            'mobile': user['mobile'],
            'name': user['name'],
            'role': user['role']
        },
        'profile': profile,
        'unread_notifications': unread_count
    })

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully.'})

# -------------------------------------------------------------
# 2. SCHOLARSHIPS API (LIST, SEARCH, FILTER, DETAILS)
# -------------------------------------------------------------
@app.route('/api/scholarships', methods=['GET'])
def get_scholarships():
    q = request.args.get('q', '').strip()
    category = request.args.get('category', '').strip()
    level = request.args.get('level', '').strip()
    state = request.args.get('state', '').strip()
    gender = request.args.get('gender', '').strip()
    status = request.args.get('status', '').strip()
    sort_by = request.args.get('sort', 'default').strip()
    
    conn = get_db()
    cursor = conn.cursor()
    
    query = "SELECT * FROM scholarships WHERE 1=1"
    params = []
    
    if q:
        query += " AND (name LIKE ? OR provider_name LIKE ? OR detailed_eligibility LIKE ? OR eligible_courses LIKE ?)"
        wildcard = f"%{q}%"
        params.extend([wildcard, wildcard, wildcard, wildcard])
        
    if category and category != 'All':
        query += " AND category = ?"
        params.append(category)
        
    if level and level != 'All':
        query += " AND (education_level LIKE ? OR education_level = 'All')"
        params.append(f"%{level}%")
        
    if state and state != 'All':
        query += " AND (eligible_states LIKE ? OR eligible_states = 'All India')"
        params.append(f"%{state}%")
        
    if gender and gender != 'All':
        if gender.lower() == 'female':
            query += " AND (gender_requirement = 'Female' OR gender_requirement = 'Any')"
        elif gender.lower() == 'transgender':
            query += " AND (gender_requirement = 'Transgender' OR gender_requirement = 'Any')"
            
    if status and status != 'All':
        query += " AND status = ?"
        params.append(status)
        
    # Sorting
    if sort_by == 'deadline':
        query += " ORDER BY deadline ASC"
    elif sort_by == 'recent':
        query += " ORDER BY id DESC"
    elif sort_by == 'name':
        query += " ORDER BY name ASC"
    elif sort_by == 'featured':
        query += " ORDER BY featured DESC, id ASC"
    else:
        query += " ORDER BY featured DESC, id ASC"
        
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    scholarships = []
    for r in rows:
        d = dict(r)
        d['required_documents'] = json.loads(d['required_documents']) if d.get('required_documents') else []
        scholarships.append(d)
        
    conn.close()
    return jsonify({'success': True, 'count': len(scholarships), 'scholarships': scholarships})

@app.route('/api/scholarships/featured', methods=['GET'])
def get_featured_scholarships():
    conn = get_db()
    cursor = conn.cursor()
    
    # Popular / Featured
    cursor.execute("SELECT * FROM scholarships WHERE featured = 1 ORDER BY views_count DESC, id ASC LIMIT 6")
    featured = [dict(r) for r in cursor.fetchall()]
    
    # Recently added
    cursor.execute("SELECT * FROM scholarships ORDER BY id DESC LIMIT 6")
    recent = [dict(r) for r in cursor.fetchall()]
    
    # Approaching deadlines (Open schemes with soonest deadlines)
    now_date = datetime.date.today().strftime('%Y-%m-%d')
    cursor.execute("""
        SELECT * FROM scholarships 
        WHERE status = 'Open' AND deadline >= ? 
        ORDER BY deadline ASC LIMIT 6
    """, (now_date,))
    upcoming = [dict(r) for r in cursor.fetchall()]
    
    # Stats
    cursor.execute("SELECT COUNT(*) FROM scholarships")
    total_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM scholarships WHERE status = 'Open'")
    open_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(DISTINCT provider_name) FROM scholarships")
    provider_count = cursor.fetchone()[0]
    
    conn.close()
    
    for lst in [featured, recent, upcoming]:
        for item in lst:
            item['required_documents'] = json.loads(item['required_documents']) if item.get('required_documents') else []
            
    return jsonify({
        'success': True,
        'stats': {
            'total_scholarships': total_count,
            'open_scholarships': open_count,
            'total_providers': provider_count
        },
        'featured': featured,
        'recently_added': recent,
        'upcoming_deadlines': upcoming
    })

@app.route('/api/scholarships/<int:scholarship_id>', methods=['GET'])
def get_scholarship_detail(scholarship_id):
    conn = get_db()
    cursor = conn.cursor()
    
    # Increment views
    cursor.execute("UPDATE scholarships SET views_count = views_count + 1 WHERE id = ?", (scholarship_id,))
    conn.commit()
    
    cursor.execute("SELECT * FROM scholarships WHERE id = ?", (scholarship_id,))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        return jsonify({'success': False, 'message': 'Scholarship not found.'}), 404
        
    sch = dict(row)
    sch['required_documents'] = json.loads(sch['required_documents']) if sch.get('required_documents') else []
    
    # Check if student has saved or tracked this scholarship
    user_id = session.get('user_id')
    is_saved = False
    tracked_info = None
    
    if user_id:
        cursor.execute("SELECT id FROM saved_scholarships WHERE user_id = ? AND scholarship_id = ?", (user_id, scholarship_id))
        is_saved = bool(cursor.fetchone())
        
        cursor.execute("SELECT * FROM tracked_applications WHERE user_id = ? AND scholarship_id = ?", (user_id, scholarship_id))
        tr = cursor.fetchone()
        if tr:
            tracked_info = dict(tr)
            
    conn.close()
    return jsonify({
        'success': True,
        'scholarship': sch,
        'is_saved': is_saved,
        'tracked_info': tracked_info
    })

# -------------------------------------------------------------
# 3. SMART ELIGIBILITY CHECKER (MAIN FEATURE)
# -------------------------------------------------------------
def safe_parse_float(val, default=0.0):
    if val is None or val == '':
        return default
    try:
        if isinstance(val, (int, float)):
            return float(val)
        cleaned = re.sub(r'[^0-9.]', '', str(val))
        return float(cleaned) if cleaned else default
    except (ValueError, TypeError):
        return default

def safe_parse_int(val, default=0):
    if val is None or val == '':
        return default
    try:
        if isinstance(val, int):
            return val
        cleaned = re.sub(r'[^0-9]', '', str(val))
        return int(cleaned) if cleaned else default
    except (ValueError, TypeError):
        return default

@app.route('/api/eligibility/check', methods=['POST'])
def check_eligibility():
    data = request.get_json() or {}
    
    # Extract student details with safe parsing and alias fallbacks
    student = {
        'name': data.get('name') or 'Student',
        'dob': data.get('dob') or '',
        'age': safe_parse_int(data.get('age'), 20),
        'gender': data.get('gender') or 'Any',
        'state': data.get('state') or 'Karnataka',
        'district': data.get('district') or '',
        'domicile_state': data.get('domicile_state') or data.get('domicile') or data.get('state') or 'Karnataka',
        'qualification': data.get('qualification') or '',
        'education_level': data.get('education_level') or 'Undergraduate',
        'course': data.get('course') or '',
        'year_of_study': data.get('year_of_study') or '1st Year',
        'institution_name': data.get('institution_name') or '',
        'institution_type': data.get('institution_type') or 'Government',
        'annual_income': safe_parse_float(data.get('annual_income') if data.get('annual_income') is not None else data.get('income'), 200000.0),
        'income_cert_available': data.get('income_cert_available') or 'Yes',
        'financial_background': data.get('financial_background') or 'Low Income',
        'category': data.get('category') or 'General',
        'minority_status': data.get('minority_status') or 'No',
        'minority_community': data.get('minority_community') or 'None',
        'disability_status': data.get('disability_status') or 'No',
        'disability_percentage': safe_parse_float(data.get('disability_percentage'), 0.0),
        'special_category': data.get('special_category') or 'None',
        'score_type': data.get('score_type') or 'Percentage',
        'academic_score': safe_parse_float(data.get('academic_score') if data.get('academic_score') is not None else data.get('marks') or data.get('score') or data.get('percentage'), 75.0),
        'backlogs': safe_parse_int(data.get('backlogs'), 0),
        'is_defence_related': safe_parse_int(data.get('is_defence_related'), 0),
        'defence_service': data.get('defence_service') or '',
        'defence_relationship': data.get('defence_relationship') or '',
        'defence_status': data.get('defence_status') or '',
        'defence_rank': data.get('defence_rank') or '',
        'sports_achievement': data.get('sports_achievement') or 'None'
    }
    
    # Calculate normalized percentage
    student['normalized_percentage'] = normalize_score(student['score_type'], student['academic_score'])
    
    # Fetch all scholarships from database
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM scholarships ORDER BY featured DESC, id ASC")
    all_sch_rows = cursor.fetchall()
    
    all_scholarships = []
    for r in all_sch_rows:
        d = dict(r)
        d['required_documents'] = json.loads(d['required_documents']) if d.get('required_documents') else []
        all_scholarships.append(d)
        
    # Run Smart Matching Engine
    result = match_all_scholarships(all_scholarships, student)
    
    # If student is logged in, automatically save / update profile
    user_id = session.get('user_id')
    if user_id:
        cursor.execute("""
            INSERT INTO student_profiles (
                user_id, dob, age, gender, state, district, domicile_state,
                qualification, education_level, course, year_of_study,
                institution_name, institution_type, annual_income, income_cert_available,
                financial_background, category, minority_status, minority_community,
                disability_status, disability_percentage, special_category,
                score_type, academic_score, normalized_percentage, backlogs,
                is_defence_related, defence_service, defence_relationship, defence_status,
                defence_rank, sports_achievement, updated_at
            ) VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP
            ) ON CONFLICT(user_id) DO UPDATE SET
                dob=excluded.dob, age=excluded.age, gender=excluded.gender, state=excluded.state,
                district=excluded.district, domicile_state=excluded.domicile_state, qualification=excluded.qualification,
                education_level=excluded.education_level, course=excluded.course, year_of_study=excluded.year_of_study,
                institution_name=excluded.institution_name, institution_type=excluded.institution_type,
                annual_income=excluded.annual_income, income_cert_available=excluded.income_cert_available,
                financial_background=excluded.financial_background, category=excluded.category,
                minority_status=excluded.minority_status, minority_community=excluded.minority_community,
                disability_status=excluded.disability_status, disability_percentage=excluded.disability_percentage,
                special_category=excluded.special_category, score_type=excluded.score_type,
                academic_score=excluded.academic_score, normalized_percentage=excluded.normalized_percentage,
                backlogs=excluded.backlogs, is_defence_related=excluded.is_defence_related,
                defence_service=excluded.defence_service, defence_relationship=excluded.defence_relationship,
                defence_status=excluded.defence_status, defence_rank=excluded.defence_rank,
                sports_achievement=excluded.sports_achievement, updated_at=CURRENT_TIMESTAMP
        """, (
            user_id, student['dob'], student['age'], student['gender'], student['state'],
            student['district'], student['domicile_state'], student['qualification'],
            student['education_level'], student['course'], student['year_of_study'],
            student['institution_name'], student['institution_type'], student['annual_income'],
            student['income_cert_available'], student['financial_background'], student['category'],
            student['minority_status'], student['minority_community'], student['disability_status'],
            student['disability_percentage'], student['special_category'], student['score_type'],
            student['academic_score'], student['normalized_percentage'], student['backlogs'],
            student['is_defence_related'], student['defence_service'], student['defence_relationship'],
            student['defence_status'], student['defence_rank'], student['sports_achievement']
        ))
        
        # Add match notification
        cursor.execute("""
            INSERT INTO notifications (user_id, title, message, type, link)
            VALUES (?, 'Eligibility Match Completed!', ?, 'match', '#eligibility-results')
        """, (user_id, f"You matched {result['stats']['eligible_count']} eligible scholarships and {result['stats']['potential_count']} potentially eligible schemes."))
        
        conn.commit()
        
    conn.close()
    
    return jsonify({
        'success': True,
        'student': student,
        'results': result
    })

# -------------------------------------------------------------
# 4. PERSONALIZED STUDENT DASHBOARD & TRACKER
# -------------------------------------------------------------
@app.route('/api/student/dashboard', methods=['GET'])
@login_required
def get_student_dashboard():
    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()
    
    # 1. Profile
    cursor.execute("SELECT u.name, u.mobile, u.role, p.* FROM users u LEFT JOIN student_profiles p ON u.id = p.user_id WHERE u.id = ?", (user_id,))
    profile_row = cursor.fetchone()
    profile = dict(profile_row) if profile_row else {}
    
    # 2. Tracked Applications
    cursor.execute("""
        SELECT t.*, s.name as scholarship_name, s.provider_name, s.category, s.amount, s.deadline, s.official_website, s.required_documents
        FROM tracked_applications t
        JOIN scholarships s ON t.scholarship_id = s.id
        WHERE t.user_id = ?
        ORDER BY t.updated_at DESC
    """, (user_id,))
    tracked_rows = cursor.fetchall()
    tracked = []
    for r in tracked_rows:
        item = dict(r)
        item['required_documents'] = json.loads(item['required_documents']) if item.get('required_documents') else []
        tracked.append(item)
        
    # 3. Saved Scholarships
    cursor.execute("""
        SELECT s.*, sav.created_at as saved_date
        FROM saved_scholarships sav
        JOIN scholarships s ON sav.scholarship_id = s.id
        WHERE sav.user_id = ?
        ORDER BY sav.created_at DESC
    """, (user_id,))
    saved_rows = cursor.fetchall()
    saved = []
    for r in saved_rows:
        item = dict(r)
        item['required_documents'] = json.loads(item['required_documents']) if item.get('required_documents') else []
        saved.append(item)
        
    # 4. Uploaded Documents
    cursor.execute("SELECT * FROM student_documents WHERE user_id = ? ORDER BY upload_date DESC", (user_id,))
    documents = [dict(r) for r in cursor.fetchall()]
    
    # 5. Calculate Metrics
    # Run eligibility check on profile to calculate total eligible
    eligible_count = 0
    if profile.get('normalized_percentage'):
        cursor.execute("SELECT * FROM scholarships")
        all_schs = [dict(r) for r in cursor.fetchall()]
        res = match_all_scholarships(all_schs, profile)
        eligible_count = res['stats']['eligible_count']
        
    applied_count = len([t for t in tracked if t['status'] in ['Application Submitted', 'Under Verification', 'Approved', 'Rejected']])
    pending_count = len([t for t in tracked if t['status'] in ['Application Started', 'Personal Information Completed', 'Documents Uploaded', 'Under Verification']])
    approved_count = len([t for t in tracked if t['status'] == 'Approved'])
    rejected_count = len([t for t in tracked if t['status'] == 'Rejected'])
    not_applied_count = max(0, eligible_count - applied_count)
    
    # 6. Upcoming Deadlines (< 30 days)
    now_str = datetime.date.today().strftime('%Y-%m-%d')
    cursor.execute("""
        SELECT id, name, provider_name, deadline, amount
        FROM scholarships
        WHERE status = 'Open' AND deadline >= ?
        ORDER BY deadline ASC LIMIT 5
    """, (now_str,))
    deadlines = [dict(r) for r in cursor.fetchall()]
    for d in deadlines:
        try:
            d_obj = datetime.datetime.strptime(d['deadline'], '%Y-%m-%d').date()
            d['days_remaining'] = (d_obj - datetime.date.today()).days
        except Exception:
            d['days_remaining'] = None
            
    conn.close()
    
    return jsonify({
        'success': True,
        'profile': profile,
        'metrics': {
            'eligible_scholarships': eligible_count,
            'applied_scholarships': applied_count,
            'pending_applications': pending_count,
            'not_yet_applied': not_applied_count,
            'approved_scholarships': approved_count,
            'rejected_applications': rejected_count
        },
        'tracked_applications': tracked,
        'saved_scholarships': saved,
        'documents': documents,
        'upcoming_deadlines': deadlines
    })

@app.route('/api/student/save-scholarship', methods=['POST'])
@login_required
def toggle_save_scholarship():
    data = request.get_json() or {}
    scholarship_id = data.get('scholarship_id')
    user_id = session['user_id']
    
    if not scholarship_id:
        return jsonify({'success': False, 'message': 'Scholarship ID required.'}), 400
        
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM saved_scholarships WHERE user_id = ? AND scholarship_id = ?", (user_id, scholarship_id))
    existing = cursor.fetchone()
    
    if existing:
        cursor.execute("DELETE FROM saved_scholarships WHERE id = ?", (existing['id'],))
        is_saved = False
        msg = "Scholarship removed from bookmarks."
    else:
        cursor.execute("INSERT INTO saved_scholarships (user_id, scholarship_id) VALUES (?, ?)", (user_id, scholarship_id))
        is_saved = True
        msg = "Scholarship saved to your bookmarks."
        
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'is_saved': is_saved, 'message': msg})

@app.route('/api/student/track-application', methods=['POST'])
@login_required
def track_application():
    data = request.get_json() or {}
    user_id = session['user_id']
    scholarship_id = data.get('scholarship_id')
    status = data.get('status', 'Application Started')
    reference_no = data.get('application_reference_no', '')
    notes = data.get('notes', '')
    applied_date = data.get('applied_date', datetime.date.today().strftime('%Y-%m-%d'))
    
    # Calculate progress percentage based on stage
    progress_map = {
        'Not Started': 0,
        'Application Started': 20,
        'Personal Information Completed': 40,
        'Documents Uploaded': 70,
        'Application Submitted': 100,
        'Under Verification': 100,
        'Approved': 100,
        'Rejected': 100
    }
    progress_pct = progress_map.get(status, 20)
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO tracked_applications (
            user_id, scholarship_id, status, progress_percentage, application_reference_no, applied_date, notes, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(user_id, scholarship_id) DO UPDATE SET
            status = excluded.status,
            progress_percentage = excluded.progress_percentage,
            application_reference_no = excluded.application_reference_no,
            applied_date = excluded.applied_date,
            notes = excluded.notes,
            updated_at = CURRENT_TIMESTAMP
    """, (user_id, scholarship_id, status, progress_pct, reference_no, applied_date, notes))
    
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': f'Application status updated to "{status}" ({progress_pct}%).'})

@app.route('/api/student/track-application/<int:scholarship_id>', methods=['DELETE'])
@login_required
def untrack_application(scholarship_id):
    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tracked_applications WHERE user_id = ? AND scholarship_id = ?", (user_id, scholarship_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Removed from application tracker.'})

# -------------------------------------------------------------
# 5. PERSONAL DOCUMENT VAULT API
# -------------------------------------------------------------
@app.route('/api/documents', methods=['GET'])
@login_required
def get_documents():
    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM student_documents WHERE user_id = ? ORDER BY upload_date DESC", (user_id,))
    docs = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'documents': docs})

@app.route('/api/documents/upload', methods=['POST'])
@login_required
def upload_document():
    user_id = session['user_id']
    doc_type = request.form.get('doc_type', 'Other Document')
    expiry_date = request.form.get('expiry_date', '')
    
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': 'No file part selected.'}), 400
        
    file = request.files['file']
    if file.filename == '':
        return jsonify({'success': False, 'message': 'No file selected.'}), 400
        
    if not allowed_file(file.filename):
        return jsonify({'success': False, 'message': 'Allowed file types: PDF, PNG, JPG, JPEG.'}), 400
        
    original_name = secure_filename(file.filename)
    extension = original_name.rsplit('.', 1)[1].lower()
    unique_filename = f"{user_id}_{uuid.uuid4().hex[:8]}.{extension}"
    save_path = os.path.join(Config.UPLOAD_FOLDER, unique_filename)
    file.save(save_path)
    file_size = os.path.getsize(save_path)
    
    conn = get_db()
    cursor = conn.cursor()
    
    # If same doc_type already exists, update or replace
    cursor.execute("SELECT id, file_path FROM student_documents WHERE user_id = ? AND doc_type = ?", (user_id, doc_type))
    existing = cursor.fetchone()
    
    if existing:
        try:
            old_path = os.path.join(Config.UPLOAD_FOLDER, existing['file_path'])
            if os.path.exists(old_path):
                os.remove(old_path)
        except Exception:
            pass
        cursor.execute("""
            UPDATE student_documents
            SET file_name = ?, file_path = ?, file_size = ?, expiry_date = ?, upload_date = CURRENT_TIMESTAMP, status = 'Uploaded'
            WHERE id = ?
        """, (original_name, unique_filename, file_size, expiry_date, existing['id']))
    else:
        cursor.execute("""
            INSERT INTO student_documents (user_id, doc_type, file_name, file_path, file_size, expiry_date, status)
            VALUES (?, ?, ?, ?, ?, ?, 'Uploaded')
        """, (user_id, doc_type, original_name, unique_filename, file_size, expiry_date))
        
    conn.commit()
    conn.close()
    
    return jsonify({
        'success': True,
        'message': f'{doc_type} successfully uploaded to your Document Vault.',
        'file_name': original_name,
        'file_path': unique_filename
    })

@app.route('/api/documents/<int:doc_id>', methods=['DELETE'])
@login_required
def delete_document(doc_id):
    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT file_path FROM student_documents WHERE id = ? AND user_id = ?", (doc_id, user_id))
    doc = cursor.fetchone()
    
    if not doc:
        conn.close()
        return jsonify({'success': False, 'message': 'Document not found.'}), 404
        
    file_path = os.path.join(Config.UPLOAD_FOLDER, doc['file_path'])
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception:
            pass
            
    cursor.execute("DELETE FROM student_documents WHERE id = ?", (doc_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Document removed from Vault.'})

@app.route('/api/documents/cross-check/<int:scholarship_id>', methods=['GET'])
@login_required
def cross_check_documents(scholarship_id):
    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT required_documents FROM scholarships WHERE id = ?", (scholarship_id,))
    sch = cursor.fetchone()
    if not sch:
        conn.close()
        return jsonify({'success': False, 'message': 'Scholarship not found.'}), 404
        
    required_docs = json.loads(sch['required_documents']) if sch['required_documents'] else []
    
    cursor.execute("SELECT doc_type, file_name, file_path, upload_date FROM student_documents WHERE user_id = ?", (user_id,))
    user_docs = cursor.fetchall()
    conn.close()
    
    uploaded_types = {d['doc_type'].lower(): dict(d) for d in user_docs}
    
    checklist = []
    for req in required_docs:
        req_clean = req.lower()
        matched = False
        matching_doc = None
        
        for ut, doc_obj in uploaded_types.items():
            # Flexible matching (e.g. "Aadhaar Card" matches "aadhaar", "Income Certificate" matches "income")
            key_words = req_clean.split()
            if any(kw in ut for kw in key_words if len(kw) > 3):
                matched = True
                matching_doc = doc_obj
                break
                
        checklist.append({
            'document_name': req,
            'is_available': matched,
            'uploaded_file': matching_doc['file_name'] if matched else None,
            'file_path': matching_doc['file_path'] if matched else None
        })
        
    total_req = len(checklist)
    available_cnt = len([c for c in checklist if c['is_available']])
    
    return jsonify({
        'success': True,
        'checklist': checklist,
        'total_required': total_req,
        'total_available': available_cnt,
        'all_ready': total_req > 0 and available_cnt == total_req
    })

# -------------------------------------------------------------
# 6. NOTIFICATION SYSTEM API
# -------------------------------------------------------------
@app.route('/api/notifications', methods=['GET'])
@login_required
def get_notifications():
    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM notifications WHERE user_id = ? ORDER BY id DESC LIMIT 20", (user_id,))
    notifs = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'notifications': notifs})

@app.route('/api/notifications/<int:notif_id>/read', methods=['POST'])
@login_required
def mark_notification_read(notif_id):
    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE notifications SET is_read = 1 WHERE id = ? AND user_id = ?", (notif_id, user_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/notifications/mark-all-read', methods=['POST'])
@login_required
def mark_all_notifications_read():
    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

# -------------------------------------------------------------
# 7. FEEDBACK SYSTEM API
# -------------------------------------------------------------
@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    data = request.get_json() or {}
    user_id = session.get('user_id')
    rating = int(data.get('rating', 5))
    easy_to_use = data.get('easy_to_use', 'Yes')
    found_scholarships = data.get('found_scholarships', 'Yes')
    information_clear = data.get('information_clear', 'Yes')
    suggestions = data.get('suggestions', '').strip()
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO feedback (user_id, rating, easy_to_use, found_scholarships, information_clear, suggestions)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, rating, easy_to_use, found_scholarships, information_clear, suggestions))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Thank you for your valuable feedback!'})

# -------------------------------------------------------------
# 8. ADMIN DASHBOARD & MANAGEMENT API
# -------------------------------------------------------------
@app.route('/api/admin/stats', methods=['GET'])
@admin_required
def get_admin_stats():
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM scholarships")
    total_sch = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'student'")
    total_students = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM tracked_applications")
    total_apps = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM feedback")
    total_feedback = cursor.fetchone()[0]
    
    cursor.execute("SELECT category, COUNT(*) as cnt FROM scholarships GROUP BY category")
    cat_breakdown = [dict(r) for r in cursor.fetchall()]
    
    cursor.execute("SELECT status, COUNT(*) as cnt FROM scholarships GROUP BY status")
    status_breakdown = [dict(r) for r in cursor.fetchall()]
    
    conn.close()
    return jsonify({
        'success': True,
        'stats': {
            'total_scholarships': total_sch,
            'total_students': total_students,
            'total_applications_tracked': total_apps,
            'total_feedback_submissions': total_feedback,
            'categories': cat_breakdown,
            'statuses': status_breakdown
        }
    })

@app.route('/api/admin/scholarships', methods=['POST'])
@admin_required
def admin_add_scholarship():
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    provider_name = data.get('provider_name', '').strip()
    category = data.get('category', 'National Government')
    education_level = data.get('education_level', 'All')
    eligible_courses = data.get('eligible_courses', 'Any')
    eligible_states = data.get('eligible_states', 'All India')
    eligible_categories = data.get('eligible_categories', 'All')
    min_percentage = float(data.get('min_percentage', 0.0) or 0.0)
    max_income = float(data.get('max_income', 99999999.0) or 99999999.0)
    gender_requirement = data.get('gender_requirement', 'Any')
    amount = data.get('amount', 'Financial Aid')
    start_date = data.get('start_date', datetime.date.today().strftime('%Y-%m-%d'))
    deadline = data.get('deadline', '')
    required_docs = json.dumps(data.get('required_documents', []))
    detailed_eligibility = data.get('detailed_eligibility', '').strip()
    application_procedure = data.get('application_procedure', '').strip()
    official_website = data.get('official_website', '').strip()
    status = data.get('status', 'Open')
    is_defence = int(data.get('is_defence_only', 0))
    is_disability = int(data.get('is_disability_only', 0))
    is_minority = int(data.get('is_minority_only', 0))
    is_girls = int(data.get('is_girls_only', 0))
    featured = int(data.get('featured', 0))
    
    if not name or not provider_name or not official_website:
        return jsonify({'success': False, 'message': 'Name, Provider Name, and Official Website are mandatory.'}), 400
        
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO scholarships (
            name, provider_name, category, education_level, eligible_courses, eligible_states,
            eligible_categories, min_percentage, max_income, gender_requirement, amount,
            start_date, deadline, required_documents, detailed_eligibility, application_procedure,
            official_website, last_verified_date, status, is_defence_only, is_disability_only,
            is_minority_only, is_girls_only, featured
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_DATE, ?, ?, ?, ?, ?, ?)
    """, (
        name, provider_name, category, education_level, eligible_courses, eligible_states,
        eligible_categories, min_percentage, max_income, gender_requirement, amount,
        start_date, deadline, required_docs, detailed_eligibility, application_procedure,
        official_website, status, is_defence, is_disability, is_minority, is_girls, featured
    ))
    new_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Scholarship added successfully!', 'id': new_id})

@app.route('/api/admin/scholarships/<int:sch_id>', methods=['PUT'])
@admin_required
def admin_edit_scholarship(sch_id):
    data = request.get_json() or {}
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("""
        UPDATE scholarships SET
            name = ?, provider_name = ?, category = ?, education_level = ?, eligible_courses = ?,
            eligible_states = ?, eligible_categories = ?, min_percentage = ?, max_income = ?,
            gender_requirement = ?, amount = ?, deadline = ?, detailed_eligibility = ?,
            application_procedure = ?, official_website = ?, status = ?, featured = ?,
            last_verified_date = CURRENT_DATE
        WHERE id = ?
    """, (
        data.get('name'), data.get('provider_name'), data.get('category'), data.get('education_level'),
        data.get('eligible_courses'), data.get('eligible_states'), data.get('eligible_categories'),
        float(data.get('min_percentage', 0)), float(data.get('max_income', 99999999)),
        data.get('gender_requirement'), data.get('amount'), data.get('deadline'),
        data.get('detailed_eligibility'), data.get('application_procedure'),
        data.get('official_website'), data.get('status'), int(data.get('featured', 0)), sch_id
    ))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Scholarship updated successfully.'})

@app.route('/api/admin/scholarships/<int:sch_id>', methods=['DELETE'])
@admin_required
def admin_delete_scholarship(sch_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM scholarships WHERE id = ?", (sch_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Scholarship deleted successfully.'})

@app.route('/api/admin/students', methods=['GET'])
@admin_required
def admin_get_students():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT u.id, u.name, u.mobile, u.created_at, u.last_login,
               p.education_level, p.course, p.institution_name, p.state, p.normalized_percentage
        FROM users u
        LEFT JOIN student_profiles p ON u.id = p.user_id
        WHERE u.role = 'student'
        ORDER BY u.id DESC
    """)
    students = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'students': students})

@app.route('/api/admin/feedback', methods=['GET'])
@admin_required
def admin_get_feedback():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT f.*, u.name, u.mobile
        FROM feedback f
        LEFT JOIN users u ON f.user_id = u.id
        ORDER BY f.id DESC
    """)
    feedback_list = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'feedback': feedback_list})

@app.route('/api/admin/broadcast-notification', methods=['POST'])
@admin_required
def admin_broadcast():
    data = request.get_json() or {}
    title = data.get('title', '').strip()
    message = data.get('message', '').strip()
    link = data.get('link', '#scholarships')
    
    if not title or not message:
        return jsonify({'success': False, 'message': 'Title and Message are required.'}), 400
        
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE role = 'student'")
    students = cursor.fetchall()
    
    rows = [(s['id'], title, message, 'info', link) for s in students]
    cursor.executemany("INSERT INTO notifications (user_id, title, message, type, link) VALUES (?, ?, ?, ?, ?)", rows)
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': f'Broadcast notification sent to {len(students)} students.'})

# -------------------------------------------------------------
# APPLICATION ENTRYPOINT
# -------------------------------------------------------------
if __name__ == '__main__':
    init_db()
    seed_default_users()
    print("=============================================================")
    print(" IKYA SCHOLARS Backend running at http://127.0.0.1:5000")
    print(" Demo Student Credentials : +91 9876543210 / Student@123")
    print(" Demo Admin Credentials   : +91 9999999999 / Admin@123")
    print("=============================================================")
    app.run(host='0.0.0.0', port=5000, debug=True)
