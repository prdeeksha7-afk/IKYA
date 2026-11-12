import json

def normalize_score(score_type: str, raw_score: float) -> float:
    """Normalize CGPA, Percentile or Percentage to a 0-100 scale."""
    if raw_score is None:
        return 0.0
    try:
        score = float(raw_score)
    except (ValueError, TypeError):
        return 0.0
        
    st = (score_type or 'Percentage').upper()
    if 'CGPA' in st:
        # Standard conversion (AICTE/CBSE multiply by 9.5, or 10-point scale)
        # If score is on 10-point scale:
        if score <= 10.0:
            return min(100.0, score * 9.5)
        elif score <= 4.0:
            return min(100.0, (score / 4.0) * 100.0)
        return min(100.0, score)
    elif 'PERCENTILE' in st:
        return min(100.0, max(0.0, score))
    else: # Percentage
        return min(100.0, max(0.0, score))

def check_level_match(scholarship_level: str, student_level: str, student_course: str = '') -> bool:
    """Check if student education level matches scholarship eligibility."""
    s_level = (scholarship_level or 'All').lower()
    st_level = (student_level or '').lower()
    st_course = (student_course or '').lower()
    
    if s_level == 'all' or 'all' in s_level:
        return True
        
    combined_student = f"{st_level} {st_course}"
    
    # Specific level mappings
    if 'school' in s_level or 'primary' in s_level or 'middle' in s_level or 'high school' in s_level:
        if any(k in combined_student for k in ['school', 'primary', 'middle', 'high school', 'class 1', 'class 2', 'class 3', 'class 4', 'class 5', 'class 6', 'class 7', 'class 8', 'class 9', 'class 10', 'sslc', 'matric']):
            return True
            
    if 'sslc' in s_level or '10th' in s_level or 'matric' in s_level:
        if any(k in combined_student for k in ['sslc', '10th', 'matric', 'secondary']):
            return True
            
    if 'puc' in s_level or '12th' in s_level or 'higher secondary' in s_level or 'intermediate' in s_level:
        if any(k in combined_student for k in ['puc', '12th', 'higher secondary', 'intermediate', '11th', '+2']):
            return True
            
    if 'diploma' in s_level or 'polytechnic' in s_level:
        if 'diploma' in combined_student or 'polytechnic' in combined_student:
            return True
            
    if 'undergraduate' in s_level or 'ug' in s_level or 'degree' in s_level:
        if any(k in combined_student for k in ['undergraduate', 'ug', 'b.', 'bachelor', 'btech', 'be', 'mbbs', 'bds', 'bsc', 'bcom', 'ba', 'bba', 'bca']):
            return True
            
    if 'postgraduate' in s_level or 'pg' in s_level or 'master' in s_level:
        if any(k in combined_student for k in ['postgraduate', 'pg', 'm.', 'master', 'mtech', 'me', 'md', 'ms', 'msc', 'mcom', 'ma', 'mba', 'mca']):
            return True
            
    if 'engineering' in s_level:
        if any(k in combined_student for k in ['engineering', 'btech', 'b.tech', 'be', 'b.e', 'mtech', 'm.tech', 'polytechnic']):
            return True
            
    if 'medical' in s_level or 'paramedical' in s_level:
        if any(k in combined_student for k in ['medical', 'mbbs', 'bds', 'bams', 'bhms', 'nursing', 'pharmacy', 'b.pharm']):
            return True
            
    if 'phd' in s_level or 'research' in s_level or 'doctoral' in s_level:
        if any(k in combined_student for k in ['phd', 'ph.d', 'research', 'doctoral', 'post doctoral']):
            return True
            
    if 'vocational' in s_level or 'iti' in s_level or 'skill' in s_level:
        if any(k in combined_student for k in ['vocational', 'iti', 'skill', 'trade']):
            return True
            
    # Substring check
    if st_level in s_level or s_level in st_level:
        return True
        
    return False

def evaluate_scholarship(scholarship: dict, student: dict) -> dict:
    """
    Evaluates a single scholarship against student details.
    Returns:
      {
        "status": "eligible" | "potentially_eligible" | "not_eligible",
        "reasons": [...],
        "scholarship": scholarship
      }
    """
    not_eligible_reasons = []
    potential_reasons = []
    
    # 1. Academic Performance
    min_pct = scholarship.get('min_percentage', 0.0) or 0.0
    student_pct = student.get('normalized_percentage', 0.0) or 0.0
    
    if min_pct > 0 and student_pct < min_pct:
        not_eligible_reasons.append(
            f"Minimum academic requirement is {min_pct:.0f}%, but your score is {student_pct:.1f}%."
        )
        
    # 2. Annual Family Income
    max_income = scholarship.get('max_income', 99999999.0) or 99999999.0
    student_income = student.get('annual_income', 0.0) or 0.0
    
    if max_income < 90000000: # Has an income cap
        if student_income > max_income:
            not_eligible_reasons.append(
                f"Annual family income (₹{student_income:,.0f}) exceeds the scheme's specified income ceiling of ₹{max_income:,.0f}."
            )
        else:
            # Within limit, check certificate
            income_cert = (student.get('income_cert_available') or 'No').lower()
            if income_cert in ['no', 'in progress', 'pending']:
                potential_reasons.append(
                    "Official Income Certificate issued by competent government authority is required to verify your income ceiling eligibility."
                )

    # 3. Gender Requirements
    gender_req = (scholarship.get('gender_requirement') or 'Any').strip()
    student_gender = (student.get('gender') or 'Any').strip()
    
    if gender_req.lower() == 'female' and student_gender.lower() != 'female':
        not_eligible_reasons.append(
            "This scholarship is exclusively reserved for female / girl applicants."
        )
    elif gender_req.lower() == 'transgender' and student_gender.lower() != 'transgender':
        not_eligible_reasons.append(
            "This scholarship is specifically reserved for transgender applicants."
        )

    # 4. Education Level & Course
    level_req = scholarship.get('education_level', 'All')
    student_level = student.get('education_level', '')
    student_course = student.get('course', '')
    
    if not check_level_match(level_req, student_level, student_course):
        not_eligible_reasons.append(
            f"Requires enrollment in {level_req} level, whereas your registered level is {student_level or 'Unspecified'}."
        )

    # 5. State / Domicile Requirement
    eligible_states = scholarship.get('eligible_states', 'All India') or 'All India'
    student_state = student.get('state', '')
    student_domicile = student.get('domicile_state', '') or student_state
    
    if eligible_states.lower() != 'all india':
        state_list = [s.strip().lower() for s in eligible_states.split(',')]
        if not (student_state.lower() in state_list or student_domicile.lower() in state_list):
            not_eligible_reasons.append(
                f"Applicable only to students with domicile / residence in {eligible_states}. Your state is {student_state}."
            )
        else:
            potential_reasons.append(
                f"State domicile certificate for {eligible_states} will be required during application verification."
            )

    # 6. Social Category / Reservation
    eligible_cats = scholarship.get('eligible_categories', 'All') or 'All'
    student_cat = student.get('category', 'General')
    
    if scholarship.get('is_minority_only', 0) == 1:
        if (student.get('minority_status') or 'No').lower() != 'yes':
            not_eligible_reasons.append(
                "Scheme is strictly reserved for students from notified religious minority communities (Muslim, Christian, Sikh, Buddhist, Jain, Parsi)."
            )
    elif eligible_cats.lower() != 'all':
        cat_list = [c.strip().lower() for c in eligible_cats.split(',')]
        if student_cat.lower() not in cat_list:
            not_eligible_reasons.append(
                f"Reserved for {eligible_cats} categories; your registered category is {student_cat}."
            )

    # 7. Defence Welfare Requirement
    if scholarship.get('is_defence_only', 0) == 1 or scholarship.get('category') == 'Defence Welfare':
        is_defence = bool(student.get('is_defence_related', 0))
        if not is_defence:
            not_eligible_reasons.append(
                "Reserved exclusively for wards, widows, or dependent family members of Indian Armed Forces personnel."
            )
        else:
            # Potential check for service certificate
            potential_reasons.append(
                "Defence Service Discharge Book / Serving Certificate / Zila Sainik Board dependent verification required."
            )

    # 8. Disability Requirement
    if scholarship.get('is_disability_only', 0) == 1:
        has_disability = (student.get('disability_status') or 'No').lower() == 'yes'
        dis_pct = student.get('disability_percentage', 0.0) or 0.0
        if not has_disability:
            not_eligible_reasons.append(
                "Reserved exclusively for students with benchmark physical disabilities (minimum 40%)."
            )
        elif dis_pct < 40.0:
            not_eligible_reasons.append(
                f"Requires minimum 40% benchmark disability; your reported disability is {dis_pct:.0f}%."
            )
        else:
            potential_reasons.append(
                "Unique Disability ID (UDID) card or government medical board disability certificate required."
            )

    # 9. Special Categories (Orphans, Single Parent, Sports)
    if 'orphan' in scholarship.get('name', '').lower() or 'orphan' in scholarship.get('detailed_eligibility', '').lower():
        if (student.get('special_category') or '').lower() != 'orphan':
            not_eligible_reasons.append("Reserved for orphan / destitute students.")
            
    if 'sports' in scholarship.get('category', '').lower() or 'sports' in scholarship.get('name', '').lower():
        sports = (student.get('sports_achievement') or 'None').lower()
        if sports in ['none', '', 'no']:
            not_eligible_reasons.append("Requires recognized district/state/national sports representation.")

    # Determine final verdict
    if not_eligible_reasons:
        return {
            "status": "not_eligible",
            "reasons": not_eligible_reasons,
            "scholarship": scholarship
        }
    elif potential_reasons:
        return {
            "status": "potentially_eligible",
            "reasons": potential_reasons,
            "scholarship": scholarship
        }
    else:
        return {
            "status": "eligible",
            "reasons": ["All verified academic, financial, category, and domicile criteria are satisfied."],
            "scholarship": scholarship
        }

def match_all_scholarships(all_scholarships: list, student_details: dict) -> dict:
    """
    Run matching algorithm across all scholarships for a given student profile.
    Returns:
      {
        "eligible": [...],
        "potentially_eligible": [...],
        "not_eligible": [...],
        "stats": { "total": N, "eligible_count": E, "potential_count": P, "not_eligible_count": NE }
      }
    """
    eligible = []
    potentially_eligible = []
    not_eligible = []
    
    for sch in all_scholarships:
        result = evaluate_scholarship(sch, student_details)
        status = result['status']
        item = {
            **result['scholarship'],
            "match_reasons": result['reasons']
        }
        
        if status == 'eligible':
            eligible.append(item)
        elif status == 'potentially_eligible':
            potentially_eligible.append(item)
        else:
            not_eligible.append(item)
            
    return {
        "eligible": eligible,
        "potentially_eligible": potentially_eligible,
        "not_eligible": not_eligible,
        "stats": {
            "total": len(all_scholarships),
            "eligible_count": len(eligible),
            "potential_count": len(potentially_eligible),
            "not_eligible_count": len(not_eligible)
        }
    }
