import sqlite3
import os
import json
from config import Config

def get_db():
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    os.makedirs(os.path.dirname(Config.DATABASE_PATH), exist_ok=True)
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    
    conn = get_db()
    cursor = conn.cursor()
    
    # 1. Users
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        mobile TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        name TEXT NOT NULL,
        role TEXT DEFAULT 'student',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_login TIMESTAMP
    )
    """)
    
    # 2. Student Profiles
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS student_profiles (
        user_id INTEGER PRIMARY KEY,
        dob TEXT,
        age INTEGER,
        gender TEXT,
        state TEXT,
        district TEXT,
        domicile_state TEXT,
        qualification TEXT,
        education_level TEXT,
        course TEXT,
        year_of_study TEXT,
        institution_name TEXT,
        institution_type TEXT,
        annual_income REAL,
        income_cert_available TEXT,
        financial_background TEXT,
        category TEXT,
        minority_status TEXT,
        minority_community TEXT,
        disability_status TEXT,
        disability_percentage REAL,
        special_category TEXT,
        score_type TEXT,
        academic_score REAL,
        normalized_percentage REAL,
        previous_marks TEXT,
        backlogs INTEGER DEFAULT 0,
        is_defence_related INTEGER DEFAULT 0,
        defence_service TEXT,
        defence_relationship TEXT,
        defence_status TEXT,
        defence_rank TEXT,
        sports_achievement TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)
    
    # 3. OTP Verifications
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS otp_verifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        mobile TEXT NOT NULL,
        otp_code TEXT NOT NULL,
        purpose TEXT NOT NULL,
        expires_at TIMESTAMP NOT NULL,
        verified INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # 4. Scholarships
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS scholarships (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        provider_name TEXT NOT NULL,
        category TEXT NOT NULL,
        education_level TEXT NOT NULL,
        eligible_courses TEXT DEFAULT 'Any',
        eligible_states TEXT DEFAULT 'All India',
        eligible_categories TEXT DEFAULT 'All',
        min_percentage REAL DEFAULT 0,
        max_income REAL DEFAULT 99999999,
        gender_requirement TEXT DEFAULT 'Any',
        amount TEXT NOT NULL,
        start_date TEXT,
        deadline TEXT,
        required_documents TEXT,
        detailed_eligibility TEXT NOT NULL,
        application_procedure TEXT NOT NULL,
        official_website TEXT NOT NULL,
        last_verified_date TEXT,
        status TEXT DEFAULT 'Open',
        is_defence_only INTEGER DEFAULT 0,
        is_disability_only INTEGER DEFAULT 0,
        is_minority_only INTEGER DEFAULT 0,
        is_girls_only INTEGER DEFAULT 0,
        views_count INTEGER DEFAULT 0,
        featured INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # 5. Student Documents
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS student_documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        doc_type TEXT NOT NULL,
        file_name TEXT NOT NULL,
        file_path TEXT NOT NULL,
        file_size INTEGER,
        upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        expiry_date TEXT,
        status TEXT DEFAULT 'Uploaded',
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)
    
    # 6. Saved Scholarships
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS saved_scholarships (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        scholarship_id INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(user_id, scholarship_id),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (scholarship_id) REFERENCES scholarships(id) ON DELETE CASCADE
    )
    """)
    
    # 7. Tracked Applications
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tracked_applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        scholarship_id INTEGER NOT NULL,
        status TEXT DEFAULT 'Application Started',
        progress_percentage INTEGER DEFAULT 20,
        application_reference_no TEXT,
        applied_date TEXT,
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(user_id, scholarship_id),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (scholarship_id) REFERENCES scholarships(id) ON DELETE CASCADE
    )
    """)
    
    # 8. Notifications
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        title TEXT NOT NULL,
        message TEXT NOT NULL,
        type TEXT DEFAULT 'info',
        link TEXT,
        is_read INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)
    
    # 9. Feedback
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS feedback (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        rating INTEGER NOT NULL,
        easy_to_use TEXT,
        found_scholarships TEXT,
        information_clear TEXT,
        suggestions TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
    )
    """)
    
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print("Database schema successfully initialized.")
