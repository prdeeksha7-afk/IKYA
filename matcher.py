import json
import re


def has_word(text: str, words) -> bool:
    """Case-insensitive whole-word / token match using regex boundaries."""
    if not text:
        return False
    low = text.lower()
    for w in words:
        pattern = r'(?<![a-z0-9])' + re.escape(w.lower()) + r'(?![a-z0-9])'
        if re.search(pattern, low):
            return True
    return False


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
        if score <= 4.0:
            return min(100.0, (score / 4.0) * 100.0)
        if score <= 10.0:
            return min(100.0, score * 9.5)
        return min(100.0, score)
    elif 'PERCENTILE' in st:
        return min(100.0, max(0.0, score))
    else:
        return min(100.0, max(0.0, score))


def infer_student_buckets(student_level: str, student_course: str) -> set:
    """Determine normalized education buckets from student's level and course."""
    st_level = (student_level or '').strip().lower()
    st_course = (student_course or '').strip().lower()
    combined = f"{st_level} {st_course}".strip()

    buckets = set()

    if has_word(st_level, ['school', 'primary', 'middle', 'high school', 'sslc', '10th', 'matric']) or has_word(st_course, ['class 1', 'class 2', 'class 3', 'class 4', 'class 5', 'class 6', 'class 7', 'class 8', 'class 9', 'class 10', 'sslc', '10th']):
        buckets.add('school')

    if has_word(st_level, ['puc', '11th', '12th', 'higher secondary', 'intermediate', '+2']) or has_word(st_course, ['puc', '11th', '12th', 'class 11', 'class 12', '+2']):
        buckets.add('puc')

    if has_word(combined, ['diploma', 'polytechnic']):
        buckets.add('diploma')

    if has_word(combined, ['vocational', 'iti', 'vhse', 'skill training']):
        buckets.add('vocational')

    if has_word(combined, ['engineering', 'b.tech', 'btech', 'b.e']) or has_word(st_course, ['be']):
        if 'postgraduate' not in st_level and 'pg' not in st_level and 'phd' not in st_level and 'm.tech' not in st_course and 'mtech' not in st_course:
            buckets.add('engineering')
            buckets.add('undergraduate')

    if has_word(combined, ['medical', 'mbbs', 'bds', 'bams', 'bhms', 'ayush', 'nursing', 'b.pharm', 'pharmacy', 'paramedical']):
        if 'postgraduate' not in st_level and 'pg' not in st_level and 'phd' not in st_level and not has_word(st_course, ['md', 'ms', 'm.pharm']):
            buckets.add('medical')
            buckets.add('undergraduate')

    if has_word(st_level, ['undergraduate', 'ug', 'bachelor', 'degree']) or has_word(st_course, ['b.sc', 'bsc', 'b.com', 'bcom', 'b.a', 'ba', 'bba', 'bca', 'llb', 'b.ed', 'bed', 'b.arch', 'barch', 'bachelor']):
        buckets.add('undergraduate')

    if has_word(st_level, ['postgraduate', 'pg', 'master', 'masters']) or has_word(st_course, ['m.tech', 'mtech', 'm.e', 'm.sc', 'msc', 'm.com', 'mcom', 'm.a', 'mba', 'mca', 'llm', 'm.pharm', 'mpharm', 'master', 'md', 'm.s']):
        buckets.add('postgraduate')

    if has_word(st_level, ['phd', 'ph.d', 'research', 'doctoral', 'post doctoral']) or has_word(st_course, ['phd', 'ph.d', 'm.phil', 'mphil', 'doctoral', 'postdoc']):
        buckets.add('phd')

    return buckets


def infer_scholarship_buckets(scholarship_level: str, eligible_courses: str = '') -> set:
    """Determine normalized education buckets accepted by the scholarship."""
    s_level = (scholarship_level or 'All').strip().lower()
    s_courses = (eligible_courses or '').strip().lower()

    if s_level == 'all' or has_word(s_level, ['all']):
        return {'all'}

    buckets = set()

    if has_word(s_level, ['school', 'primary', 'middle', 'high school', 'sslc', '10th', 'matric']):
        buckets.add('school')
        if has_word(s_courses, ['class 11', 'class 12', '11', '12', 'puc', 'higher secondary']):
            buckets.add('puc')

    if has_word(s_level, ['puc', '11th', '12th', 'higher secondary', 'intermediate', '+2']):
        buckets.add('puc')

    if has_word(s_level, ['diploma', 'polytechnic']):
        buckets.add('diploma')

    if has_word(s_level, ['vocational', 'iti', 'skill', 'vhse']):
        buckets.add('vocational')

    if has_word(s_level, ['engineering']):
        buckets.add('engineering')

    if has_word(s_level, ['medical', 'paramedical']):
        buckets.add('medical')

    if has_word(s_level, ['undergraduate', 'ug', 'degree']):
        buckets.add('undergraduate')

    if has_word(s_level, ['postgraduate', 'pg', 'master', 'masters']):
        buckets.add('postgraduate')

    if has_word(s_level, ['phd', 'ph.d', 'research', 'doctoral', 'post doctoral']):
        buckets.add('phd')

    # Check multi-level eligible_courses ONLY when the scheme explicitly lists them (e.g., "Class 11, 12, Degree, PG")
    if has_word(s_courses, ['diploma', 'polytechnic']) and 'undergraduate' in buckets:
        buckets.add('diploma')
    if has_word(s_courses, ['iti', 'vocational']) and ('undergraduate' in buckets or 'school' in buckets):
        buckets.add('vocational')
    if has_word(s_courses, ['puc', 'class 11', 'class 12', 'higher secondary']) and 'undergraduate' in buckets:
        buckets.add('puc')

    return buckets


def check_level_match(scholarship_level: str, student_level: str, student_course: str = '', eligible_courses: str = '') -> bool:
    """Check if student education level strictly matches scholarship eligibility."""
    sch_buckets = infer_scholarship_buckets(scholarship_level, eligible_courses)
    if 'all' in sch_buckets:
        return True

    stu_buckets = infer_student_buckets(student_level, student_course)
    if not stu_buckets:
        return False

    # If scholarship specifically requires engineering, student must have engineering
    if sch_buckets == {'engineering'}:
        return 'engineering' in stu_buckets

    # If scholarship specifically requires medical, student must have medical
    if sch_buckets == {'medical'}:
        return 'medical' in stu_buckets

    return bool(sch_buckets & stu_buckets)


def check_course_compatibility(scholarship: dict, student: dict) -> list:
    """Return list of incompatibility reasons if scholarship targets a specific stream/discipline."""
    reasons = []
    name = (scholarship.get('name') or '').lower()
    courses = (scholarship.get('eligible_courses') or '').lower()
    details = (scholarship.get('detailed_eligibility') or '').lower()
    stu_level = (student.get('education_level') or '').lower()
    stu_course = (student.get('course') or '').lower()
    stu_inst = (student.get('institution_name') or '').lower()
    combined_stu = f"{stu_level} {stu_course}".strip()

    # 1. Overseas / Foreign Study Schemes
    if any(k in f"{name} {courses}" for k in ['abroad', 'overseas', 'foreign universities', 'studies in france', 'uk universities', 'qs top 500']):
        if not any(k in f"{stu_course} {stu_inst}" for k in ['abroad', 'overseas', 'foreign', 'usa', 'uk', 'france', 'germany', 'canada', 'australia', 'europe']):
            reasons.append("Applicable only to students admitted to eligible universities abroad / overseas.")
            return reasons

    # 2. Agriculture / Horticulture / Forestry / Fisheries / Veterinary Schemes
    if has_word(courses, ['agriculture', 'horticulture', 'forestry', 'fisheries', 'm.v.sc', 'b.v.sc']) and not has_word(courses, ['degree', 'engineering', 'medical', 'arts', 'science', 'commerce']):
        if not has_word(combined_stu, ['agriculture', 'agri', 'horticulture', 'forestry', 'fisheries', 'veterinary', 'bvsc', 'mvsc']):
            reasons.append("Restricted specifically to Agriculture, Horticulture, Forestry, Fisheries, or Veterinary programs.")
            return reasons

    # 3. Cultural / Traditional Arts / Dance / Music / Theatre / Crafts
    if has_word(courses, ['traditional arts', 'classical music', 'carnatic', 'hindustani', 'dance']) and not has_word(courses, ['degree', 'class 1', 'class 10']):
        if not has_word(combined_stu, ['art', 'arts', 'dance', 'music', 'theatre', 'craft', 'cultural', 'fine arts', 'performing']):
            reasons.append("Restricted to students training in recognized Traditional Arts, Classical Music, Dance, Theatre, or Crafts.")
            return reasons

    # 4. Pure Non-Professional Master's / PG-titled courses or Commerce/Management-only
    if 'post-graduation' in name or 'post graduation' in name or 'postgraduate' in name:
        if not has_word(stu_level, ['postgraduate', 'pg', 'master', 'phd']):
            reasons.append("Applicable only to Postgraduate / Master's degree students.")
            return reasons

    if 'non-professional master' in courses or (has_word(courses, ['m.a', 'm.sc', 'm.com']) and not has_word(courses, ['m.tech', 'mtech', 'mba', 'mca', 'medical', 'engineering', 'any', 'degree'])):
        if has_word(combined_stu, ['m.tech', 'mtech', 'm.e', 'mba', 'mca', 'md', 'ms', 'engineering', 'medical', 'mbbs', 'b.tech']):
            reasons.append("Applicable only to non-professional Master's courses (M.A., M.Sc., M.Com.).")
            return reasons

    # Commerce / Management / Finance / Law / Dental specific schemes
    if any(k in f"{name} {courses}" for k in ['commerce and management', 'b.com, bba', 'bba, bms', 'chartered accountancy']):
        if not has_word(combined_stu, ['commerce', 'management', 'b.com', 'bcom', 'bba', 'bms', 'mba', 'm.com', 'finance', 'ca', 'accounts']):
            reasons.append("Restricted specifically to Commerce, Finance, and Management students.")
            return reasons

    if 'for bds' in name and not has_word(combined_stu, ['bds', 'dental']):
        reasons.append("Applicable specifically to BDS (Dental) students.")
        return reasons

    # 5. Engineering-specific course listed inside Undergraduate level (e.g. DAAD WISE)
    if (scholarship.get('education_level') or '').lower() == 'undergraduate':
        is_eng_only_course = (
            has_word(courses, ['b.tech', 'b.e', 'engineering'])
            and not has_word(courses, ['any', 'arts', 'commerce', 'science', 'medical', 'mbbs', 'degree', 'diploma', 'puc', 'class 11', 'law', 'management', 'pharmacy'])
        )
        if is_eng_only_course and not has_word(combined_stu, ['engineering', 'b.tech', 'btech', 'b.e', 'dual degree']):
            reasons.append("Restricted to Engineering / B.Tech / B.E. students.")
            return reasons

        # Medical-specific course listed inside Undergraduate level
        is_med_only_course = (
            has_word(courses, ['mbbs', 'bds', 'bams', 'bhms', 'ayush', 'nursing', 'b.pharm'])
            and not has_word(courses, ['engineering', 'b.tech', 'arts', 'commerce', 'science', 'any', 'degree', 'diploma', 'puc'])
        )
        if is_med_only_course and not has_word(combined_stu, ['medical', 'mbbs', 'bds', 'bams', 'bhms', 'ayush', 'nursing', 'pharmacy', 'b.pharm']):
            reasons.append("Restricted to Medical / MBBS / BDS / AYUSH / Nursing / Pharmacy students.")
            return reasons

    # 6. Premier Institutions (IITs, IIMs, NITs, AIIMS, NLS, BITS, IISER, IISc)
    premier_tokens = ['iit', 'iits', 'iitians', 'iim', 'iims', 'nit', 'nits', 'aiims', 'nls', 'iiit', 'iiits', 'iisc', 'iiser', 'bits pilani', 'xlri', 'premier institutes', 'premier institutions']
    if has_word(f"{name} {courses}", premier_tokens) and not has_word(courses, ['any regular', 'any', 'arts']):
        if not stu_inst or not has_word(stu_inst, ['iit', 'iim', 'nit', 'aiims', 'nls', 'iiit', 'iisc', 'iiser', 'bits', 'xlri', 'national law', 'indian institute']):
            reasons.append(f"Applicable only to students enrolled in specified premier institutions ({scholarship.get('eligible_courses')}).")
            return reasons

    return reasons


def evaluate_scholarship(scholarship: dict, student: dict) -> dict:
    """
    Evaluates a single scholarship against student-provided details.
    Returns:
      {
        "status": "eligible" | "potentially_eligible" | "not_eligible",
        "reasons": [...],
        "scholarship": scholarship
      }
    """
    not_eligible_reasons = []
    potential_reasons = []

    name_lower = (scholarship.get('name') or '').lower()
    details_lower = (scholarship.get('detailed_eligibility') or '').lower()
    courses_lower = (scholarship.get('eligible_courses') or '').lower()
    combined_sch_text = f"{name_lower} {details_lower} {courses_lower}"

    # 0. Scheme Open Status
    if (scholarship.get('status') or 'Open').strip().lower() != 'open':
        not_eligible_reasons.append(f"This scholarship is currently marked as '{scholarship.get('status')}'.")

    # 1. Academic Performance
    min_pct = scholarship.get('min_percentage', 0.0) or 0.0
    student_pct = student.get('normalized_percentage', 0.0) or 0.0

    if min_pct > 0 and student_pct < min_pct:
        not_eligible_reasons.append(
            f"Minimum academic requirement is {min_pct:.0f}%, but your normalized score is {student_pct:.1f}%."
        )

    # 1b. Active Backlogs Check
    backlogs = int(student.get('backlogs', 0) or 0)
    if backlogs > 0:
        not_eligible_reasons.append(
            f"Most verified schemes require zero active academic backlogs; you reported {backlogs} active backlog(s)."
        )

    # 2. Annual Family Income
    max_income = scholarship.get('max_income', 99999999.0) or 99999999.0
    student_income = student.get('annual_income', 0.0) or 0.0

    if max_income < 90000000:
        if student_income > max_income:
            not_eligible_reasons.append(
                f"Annual family income (₹{student_income:,.0f}) exceeds the scheme's specified income ceiling of ₹{max_income:,.0f}."
            )
        else:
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

    # 4. Education Level & Course / Discipline Compatibility
    level_req = scholarship.get('education_level', 'All')
    student_level = student.get('education_level', '')
    student_course = student.get('course', '')

    if not check_level_match(level_req, student_level, student_course, scholarship.get('eligible_courses', '')):
        not_eligible_reasons.append(
            f"Requires enrollment in {level_req} level, whereas your entered level is {student_level or 'Unspecified'}."
        )
    else:
        course_issues = check_course_compatibility(scholarship, student)
        not_eligible_reasons.extend(course_issues)

    # 4b. Government Institution Only check
    stu_inst_type = (student.get('institution_type') or '').lower()
    if any(k in combined_sch_text for k in ['in govt colleges', 'government colleges only', 'government schools only', 'govt institutions only']):
        if stu_inst_type == 'private':
            not_eligible_reasons.append("Scheme is applicable only to students studying in Government institutions.")

    # 5. State / Domicile Requirement
    eligible_states = scholarship.get('eligible_states', 'All India') or 'All India'
    student_state = (student.get('state') or '').strip()
    student_domicile = (student.get('domicile_state') or student_state).strip()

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

    # 6. Social Category / Reservation / Minority
    eligible_cats = scholarship.get('eligible_categories', 'All') or 'All'
    student_cat = (student.get('category') or 'General').strip()

    is_strict_minority = (scholarship.get('is_minority_only', 0) == 1) or (
        'minority' in name_lower and eligible_cats.lower() == 'all'
    )
    if is_strict_minority:
        if (student.get('minority_status') or 'No').lower() != 'yes':
            not_eligible_reasons.append(
                "Scheme is strictly reserved for students from notified religious minority communities (Muslim, Christian, Sikh, Buddhist, Jain, Parsi)."
            )
    elif eligible_cats.lower() != 'all':
        cat_list = [c.strip().lower() for c in eligible_cats.split(',')]
        if student_cat.lower() not in cat_list:
            not_eligible_reasons.append(
                f"Reserved for {eligible_cats} categories; your selected category is {student_cat}."
            )

    # 7. Defence Welfare Requirement
    is_defence = bool(int(student.get('is_defence_related', 0) or 0))
    if scholarship.get('is_defence_only', 0) == 1 or scholarship.get('category') == 'Defence Welfare':
        if not is_defence:
            not_eligible_reasons.append(
                "Reserved exclusively for wards, widows, or dependent family members of Indian Armed Forces personnel."
            )
        else:
            potential_reasons.append(
                "Defence Service Discharge Book / Serving Certificate / Zila Sainik Board dependent verification required."
            )

    # 8. Disability Requirement
    if scholarship.get('is_disability_only', 0) == 1 or scholarship.get('category') == 'Disability':
        has_disability = (student.get('disability_status') or 'No').lower() == 'yes'
        dis_pct = float(student.get('disability_percentage', 0.0) or 0.0)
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

    # 9. Special Categories (Single Girl Child, Orphan, Single Parent, Rural, Occupational, Sports)
    special_cat = (student.get('special_category') or 'None').strip().lower()
    def_status = (student.get('defence_status') or '').strip().lower()

    if 'single girl child' in combined_sch_text:
        if student_gender.lower() != 'female' or special_cat != 'single girl child':
            not_eligible_reasons.append(
                "Reserved exclusively for Single Girl Child applicants (must select 'Single Girl Child' in Special Category)."
            )

    if 'aicte swanath' in name_lower:
        qualifies_swanath = (
            special_cat in ['orphan', 'single parent']
            or (is_defence and 'deceased' in def_status)
        )
        if not qualifies_swanath:
            not_eligible_reasons.append(
                "Reserved for orphans, children who lost parent(s) to COVID-19, or wards of Armed Forces/Paramilitary personnel martyred in action."
            )
    elif any(k in combined_sch_text for k in ['loss of earning parent', 'loss of both parents', 'orphan']):
        if 'loss of earning parent' in combined_sch_text or 'single parent' in combined_sch_text:
            if special_cat not in ['orphan', 'single parent']:
                not_eligible_reasons.append(
                    "Reserved for students who lost an earning parent/guardian or are orphans (select Orphan / Single Parent in Special Category)."
                )
        elif special_cat != 'orphan':
            not_eligible_reasons.append("Reserved exclusively for orphan / destitute students.")

    if any(k in combined_sch_text for k in ['beedi', 'cine worker', 'iron ore', 'fisherman', 'maralu vokkalu', 'uzhavar', 'farmers\' children', 'construction worker', 'daughters of drivers', 'drivers\' daughters', 'commercial drivers']):
        not_eligible_reasons.append(
            "Reserved for children/daughters of verified workers, commercial drivers, farmers, or fishermen in the specific occupational welfare scheme."
        )

    if any(k in combined_sch_text for k in ['slum and rural', 'rural children']):
        if special_cat != 'rural background':
            not_eligible_reasons.append("Specifically targeted at students from notified rural / underprivileged communities.")

    if 'sports' in (scholarship.get('category') or '').lower() or 'sports' in name_lower:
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
