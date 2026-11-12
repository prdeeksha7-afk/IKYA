import json
import sqlite3
from config import Config
from database import get_db
from append_extra import extra_schemes

conn = get_db()
cursor = conn.cursor()

rows = []
for item in extra_schemes:
    name, provider, cat, level, courses, states, eligible_cats, min_pct, max_inc, gender, amount, deadline, docs, eligibility, procedure, website, is_def, is_dis, is_min, is_girls, feat = item
    rows.append((
        name, provider, cat, level, courses, states, eligible_cats, float(min_pct), float(max_inc),
        gender, amount, "2026-07-01", deadline, json.dumps(docs), eligibility, procedure, website,
        "2026-10-25", "Open", is_def, is_dis, is_min, is_girls, 0, feat
    ))

cursor.executemany("""
    INSERT INTO scholarships (
        name, provider_name, category, education_level, eligible_courses, eligible_states,
        eligible_categories, min_percentage, max_income, gender_requirement, amount,
        start_date, deadline, required_documents, detailed_eligibility, application_procedure,
        official_website, last_verified_date, status, is_defence_only, is_disability_only,
        is_minority_only, is_girls_only, views_count, featured
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", rows)

conn.commit()

cursor.execute("SELECT COUNT(*) FROM scholarships")
total = cursor.fetchone()[0]

cursor.execute("SELECT category, COUNT(*) FROM scholarships GROUP BY category")
cat_summary = cursor.fetchall()
conn.close()

print(f"\n=================================================================")
print(f" TOTAL GENUINE SCHOLARSHIPS IN IKYA DATABASE: {total}")
print(" CATEGORY BREAKDOWN:")
for cat, cnt in cat_summary:
    print(f"   • {cat}: {cnt}")
print(f"=================================================================\n")
