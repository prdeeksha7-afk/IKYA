import json
import sqlite3
from database import get_db

def build_scholarships():
    items = []
    
    # Helper to add scholarship
    def add_s(name, provider, cat, level, courses, states, eligible_cats, min_pct, max_inc, gender, amount, 
              deadline, docs, eligibility, procedure, website, is_def=0, is_dis=0, is_min=0, is_girls=0, feat=0, status="Open", start="2026-07-01"):
        items.append({
            "name": name,
            "provider_name": provider,
            "category": cat,
            "education_level": level,
            "eligible_courses": courses,
            "eligible_states": states,
            "eligible_categories": eligible_cats,
            "min_percentage": float(min_pct),
            "max_income": float(max_inc),
            "gender_requirement": gender,
            "amount": amount,
            "start_date": start,
            "deadline": deadline,
            "required_documents": json.dumps(docs),
            "detailed_eligibility": eligibility,
            "application_procedure": procedure,
            "official_website": website,
            "last_verified_date": "2026-10-25",
            "status": status,
            "is_defence_only": is_def,
            "is_disability_only": is_dis,
            "is_minority_only": is_min,
            "is_girls_only": is_girls,
            "featured": feat
        })

    # =========================================================================
    # PART 1: NATIONAL GOVERNMENT SCHOLARSHIPS (NSP & CENTRAL MINISTRIES) - 35
    # =========================================================================
    add_s("Central Sector Scheme of Scholarship for College and University Students",
          "Department of Higher Education, Ministry of Education, Govt. of India",
          "National Government", "Undergraduate", "Degree, Engineering, Medical, Arts, Science, Commerce", "All India", "All",
          80.0, 450000, "Any", "₹12,000 to ₹20,000 per annum", "2026-11-30",
          ["Aadhaar Card", "Class 12 Marks Card", "Income Certificate", "Bank Passbook", "College Bonafide Certificate"],
          "Students above 80th percentile in relevant stream in Class 12 board examination pursuing regular degree/diploma courses in recognized institutions. Annual family income must not exceed ₹4.50 Lakh.",
          "Apply online through the National Scholarship Portal (NSP) at scholarships.gov.in.",
          "https://scholarships.gov.in", feat=1)

    add_s("Post-Matric Scholarship for SC Students",
          "Ministry of Social Justice and Empowerment, Govt. of India",
          "National Government", "Undergraduate", "Any Post-Matric, ITI, Diploma, Degree, PG, Professional", "All India", "SC",
          50.0, 250000, "Any", "Full tuition fee waiver + up to ₹13,500 annual maintenance allowance", "2026-12-15",
          ["Aadhaar Card", "Caste Certificate", "Income Certificate", "Previous Exam Marks Card", "Fee Receipt", "Bank Passbook"],
          "Applicable to Scheduled Caste (SC) students studying at post-matriculation or post-secondary stage. Family income from all sources must not exceed ₹2,50,000 per annum.",
          "Apply via State Scholarship Portal (SSP) or National Scholarship Portal (NSP) depending on domicile state.",
          "https://scholarships.gov.in", feat=1)

    add_s("Post-Matric Scholarship for ST Students",
          "Ministry of Tribal Affairs, Govt. of India",
          "National Government", "Undergraduate", "Any Post-Matric, ITI, Diploma, Degree, PG, Professional", "All India", "ST",
          50.0, 250000, "Any", "100% compulsory non-refundable fees + ₹1,200/month maintenance allowance", "2026-12-20",
          ["Aadhaar Card", "Tribe/ST Certificate", "Income Certificate", "Marks Card", "Bank Passbook"],
          "Open to genuine Scheduled Tribe candidates pursuing post-secondary education. Family income must not exceed ₹2,50,000 per year.",
          "Submit online application on the National Scholarship Portal or state tribal welfare portal with valid ST certificate.",
          "https://tribal.nic.in", feat=1)

    add_s("Pre-Matric Scholarship for SC Students (Classes 9 and 10)",
          "Ministry of Social Justice and Empowerment, Govt. of India",
          "National Government", "School", "Class 9, Class 10", "All India", "SC",
          45.0, 250000, "Any", "₹3,500 to ₹7,000 per annum + book grant", "2026-11-25",
          ["Aadhaar Card", "Caste Certificate", "Income Certificate", "Class 8/9 Marks Sheet", "Bank Account Details"],
          "Students belonging to SC community studying in Class 9 or 10 in a recognized school. Annual family income within ₹2.50 Lakh.",
          "Online through state scholarship portals or NSP. Forwarded by head of school.",
          "https://scholarships.gov.in")

    add_s("Pre-Matric Scholarship for ST Students (Classes 9 and 10)",
          "Ministry of Tribal Affairs, Govt. of India",
          "National Government", "School", "Class 9, Class 10", "All India", "ST",
          45.0, 250000, "Any", "₹3,500 for day scholars, ₹7,000 for hostellers", "2026-11-25",
          ["Aadhaar Card", "ST Caste Certificate", "Income Certificate", "Previous School Marks Card"],
          "Scheduled Tribe students studying full-time in government or recognized private schools in Class 9 or 10. Family income ceiling ₹2.5 Lakh.",
          "Register on the National Scholarship Portal (NSP) with student credentials and school AISHE/DISE code.",
          "https://scholarships.gov.in")

    add_s("Merit-cum-Means Scholarship for Professional and Technical Courses CS",
          "Ministry of Minority Affairs, Govt. of India",
          "National Government", "Undergraduate", "Engineering, Medical, Architecture, Pharmacy, Management, Law", "All India", "All",
          50.0, 250000, "Any", "Up to ₹20,000 per annum course fee + ₹10,000 maintenance", "2026-12-10",
          ["Aadhaar Card", "Minority Community Self-Declaration", "Income Certificate", "Class 12 / Degree Marks Card", "Fee Receipt"],
          "Students belonging to notified minority communities (Muslim, Christian, Sikh, Buddhist, Jain, Parsi) pursuing professional/technical graduate or post-graduate courses. Minimum 50% marks in previous exam.",
          "Online application at scholarships.gov.in under Ministry of Minority Affairs section.",
          "https://scholarships.gov.in", is_min=1, feat=1)

    add_s("Post-Matric Scholarship Scheme for Minorities",
          "Ministry of Minority Affairs, Govt. of India",
          "National Government", "Undergraduate", "PUC, ITI, Diploma, Arts, Science, Commerce, B.A, B.Sc, B.Com, M.A, M.Com", "All India", "All",
          50.0, 200000, "Any", "Actual admission/course fee + up to ₹10,000/year allowance", "2026-12-10",
          ["Aadhaar Card", "Minority Certificate / Self-Declaration", "Income Certificate", "Previous Marks Card", "Bank Passbook"],
          "Notified minority students from Class 11 to Ph.D. level with at least 50% marks in previous final exam. Annual family income under ₹2.00 Lakh.",
          "Apply on NSP portal (scholarships.gov.in).",
          "https://scholarships.gov.in", is_min=1)

    add_s("Begum Hazrat Mahal National Scholarship",
          "Maulana Azad Education Foundation, Ministry of Minority Affairs",
          "Girls Education", "School", "Class 9, Class 10, Class 11, Class 12", "All India", "All",
          55.0, 200000, "Female", "₹5,000 for Class 9 & 10; ₹6,000 for Class 11 & 12", "2026-11-30",
          ["Aadhaar Card", "School Bonafide Certificate", "Minority Community Certificate", "Income Certificate", "Previous Marksheet"],
          "Exclusively for meritorious girl students belonging to national minority communities studying in Classes 9 to 12. Minimum 55% marks required.",
          "Apply via NSP portal under Begum Hazrat Mahal scheme.",
          "https://scholarships.gov.in", is_min=1, is_girls=1, feat=1)

    add_s("AICTE Pragati Scholarship for Girls (Degree)",
          "All India Council for Technical Education (AICTE)",
          "Girls Education", "Engineering", "B.Tech, B.E, B.Arch, B.Pharm, 1st Year or 2nd Year Lateral Entry", "All India", "All",
          60.0, 800000, "Female", "₹50,000 per annum for every year of study", "2026-12-31",
          ["Aadhaar Card", "AICTE Approval Institution Admission Proof", "Class 12 / Diploma Marks Card", "Family Income Certificate", "Tuition Fee Receipt"],
          "Female students admitted to 1st year degree level technical courses in AICTE approved institutions through centralized state/central counseling. Maximum 2 girls per family. Family income below ₹8 Lakh.",
          "Apply via National Scholarship Portal (NSP) with valid AICTE institutional registration.",
          "https://www.aicte-india.org", is_girls=1, feat=1)

    add_s("AICTE Pragati Scholarship for Girls (Diploma)",
          "All India Council for Technical Education (AICTE)",
          "Girls Education", "Diploma", "Polytechnic Diploma in Engineering / Technology", "All India", "All",
          60.0, 800000, "Female", "₹50,000 per annum for 3 years", "2026-12-31",
          ["Aadhaar Card", "Class 10 / SSLC Marks Card", "Polytechnic Admission Letter", "Income Certificate", "Bank Details"],
          "Girl students entering 1st year or 2nd year (lateral entry) of AICTE recognized diploma program. Family income up to ₹8,00,000 per annum.",
          "Submit form online on NSP portal under AICTE schemes.",
          "https://www.aicte-india.org", is_girls=1)

    add_s("AICTE Saksham Scholarship Scheme for Differently-Abled (Degree)",
          "All India Council for Technical Education (AICTE)",
          "Disability", "Engineering", "B.Tech, B.E, Professional Technical Degrees", "All India", "All",
          50.0, 800000, "Any", "₹50,000 per year towards tuition & equipment", "2026-12-31",
          ["Aadhaar Card", "Disability Certificate (Min 40%)", "AICTE College Admission Proof", "Income Certificate", "Bank Passbook"],
          "Specially-abled student having disability not less than 40% admitted to 1st year of technical degree in AICTE approved institution. Income under ₹8 Lakh.",
          "Online through National Scholarship Portal.",
          "https://www.aicte-india.org", is_dis=1, feat=1)

    add_s("AICTE Saksham Scholarship Scheme for Differently-Abled (Diploma)",
          "All India Council for Technical Education (AICTE)",
          "Disability", "Diploma", "Polytechnic Diploma in Engineering & Technology", "All India", "All",
          50.0, 800000, "Any", "₹50,000 per year for 3 years", "2026-12-31",
          ["Aadhaar Card", "Disability Certificate (Min 40%)", "Polytechnic Admission Letter", "Income Certificate", "Bank Details"],
          "Specially-abled student having disability not less than 40% admitted to 1st year of technical diploma in AICTE approved institution. Income under ₹8 Lakh.",
          "Online through National Scholarship Portal.",
          "https://www.aicte-india.org", is_dis=1)

    add_s("AICTE Swanath Scholarship Scheme (Degree & Diploma)",
          "All India Council for Technical Education (AICTE)",
          "National Government", "Undergraduate", "Engineering, Technology, Diploma, Degree", "All India", "All",
          50.0, 800000, "Any", "₹50,000 per annum for entire course duration", "2026-12-31",
          ["Aadhaar Card", "Death Certificate of parents / Martyr Certificate", "College Bonafide", "Income Certificate"],
          "For orphans, wards of parents who died due to Covid-19, and wards of Armed Forces/Central Paramilitary Forces personnel martyred in action. Studying in AICTE institutions.",
          "Apply on NSP under AICTE Swanath Scheme tab.",
          "https://www.aicte-india.org", feat=1)

    add_s("Ishan Uday Special Scholarship Scheme for NER",
          "University Grants Commission (UGC)",
          "National Government", "Undergraduate", "General Degree, Technical, Medical, Professional Degrees",
          "Assam, Arunachal Pradesh, Manipur, Meghalaya, Mizoram, Nagaland, Sikkim, Tripura", "All",
          55.0, 450000, "Any", "₹5,400 to ₹7,800 per month for entire course duration", "2026-12-15",
          ["NER Domicile Certificate", "Class 12 Marksheet", "Income Certificate", "Admission Letter", "Aadhaar Card"],
          "Students with domicile of North Eastern Region who passed Class 12 and enrolled in 1st year of general or technical degree courses. Family income below ₹4.50 Lakh.",
          "Apply on NSP under UGC Schemes -> Ishan Uday.",
          "https://www.ugc.gov.in", feat=1)

    add_s("PG Indira Gandhi Scholarship for Single Girl Child",
          "University Grants Commission (UGC)",
          "Girls Education", "Postgraduate", "M.A, M.Sc, M.Com, Non-professional Master's Degree", "All India", "All",
          50.0, 99999999, "Female", "₹36,200 per annum for 2 years", "2026-12-20",
          ["Single Girl Child Affidavit on ₹50 Stamp Paper", "Undergraduate Degree Certificate", "PG Admission Letter", "Aadhaar Card"],
          "Any single girl child of her parents (no brothers, no sisters) who has taken admission in regular, full-time 1st year Master's degree program in recognized university. Age under 30.",
          "Apply on NSP portal UGC section with notarized stamp affidavit.",
          "https://www.ugc.gov.in", is_girls=1, feat=1)

    add_s("PG Scholarship for University Rank Holders (1st and 2nd Rank)",
          "University Grants Commission (UGC)",
          "National Government", "Postgraduate", "Master's Degree (M.A, M.Sc, M.Com)", "All India", "All",
          60.0, 99999999, "Any", "₹3,100 per month for 2 years (₹37,200/year)", "2026-12-20",
          ["University Rank Certificate (Rank 1 or 2)", "UG Degree Certificate", "PG Admission Proof", "Aadhaar Card"],
          "Students who secured 1st or 2nd university rank in Bachelor's degree and admitted to regular postgraduate course. Age under 30 years.",
          "Submit via NSP with official verification from university registrar.",
          "https://www.ugc.gov.in")

    add_s("National Means-cum-Merit Scholarship Scheme (NMMSS)",
          "Department of School Education & Literacy, Ministry of Education",
          "National Government", "School", "Class 9, Class 10, Class 11, Class 12", "All India", "All",
          55.0, 350000, "Any", "₹12,000 per annum (₹1,000 per month)", "2026-11-30",
          ["NMMSS Selection Examination Scorecard", "Class 7/8 Marksheet", "Income Certificate", "Aadhaar Card", "Bank Account Details"],
          "Meritorious students studying in government/local body/aided schools whose parents' annual income is up to ₹3.50 Lakh and who qualified state level NMMS test in Class 8.",
          "Apply on NSP portal after clearing state NMMS selection exam.",
          "https://scholarships.gov.in", feat=1)

    add_s("Scholarship for Higher Education (SHE) - INSPIRE",
          "Department of Science and Technology (DST), Govt. of India",
          "National Government", "Undergraduate", "B.Sc, B.S, Integrated M.Sc in Natural and Basic Sciences", "All India", "All",
          85.0, 99999999, "Any", "₹80,000 per year (₹60,000 scholarship + ₹20,000 summer mentorship project)", "2026-12-15",
          ["Class 12 Marksheet", "Top 1% Board Advisory Note", "College Enrollment Certificate", "SBI Bank Account Details"],
          "Students in top 1% in Class 12 board examination or rank in JEE/NEET opting for B.Sc/Integrated M.Sc in basic natural sciences (Physics, Chemistry, Maths, Biology, etc.).",
          "Apply online at online-inspire.gov.in portal.",
          "https://online-inspire.gov.in", feat=1)

    add_s("CSIR Junior Research Fellowship (JRF)",
          "Council of Scientific and Industrial Research (CSIR)",
          "National Government", "PhD", "M.Sc, Integrated BS-MS, B.Tech, B.Pharm, MBBS enrolled in Ph.D.", "All India", "All",
          55.0, 99999999, "Any", "₹37,000/month (JRF) + ₹42,000/month (SRF) + HRA + ₹20,000 annual contingency", "2026-11-20",
          ["CSIR-UGC NET JRF Scorecard", "Master Degree Certificate", "Ph.D. Registration Proof", "Aadhaar Card"],
          "Candidates who qualified Joint CSIR-UGC NET for JRF in Chemical, Earth, Life, Mathematical, or Physical Sciences. Age limit 28 years.",
          "Qualify CSIR-UGC NET exam conducted by NTA and apply through CSIR HRDG portal.",
          "https://csirhrdg.res.in", feat=1)

    add_s("UGC NET Junior Research Fellowship (JRF) Humanities & Commerce",
          "University Grants Commission (UGC)",
          "National Government", "PhD", "Ph.D. in Humanities, Social Sciences, Commerce, Management, Languages", "All India", "All",
          55.0, 99999999, "Any", "₹37,000/month for first 2 years; ₹42,000/month for remaining 3 years + HRA", "2026-11-30",
          ["UGC-NET JRF Award Letter", "Postgraduate Degree Marksheet", "Ph.D. Enrolment Certificate", "Aadhaar Card"],
          "Candidates securing JRF in UGC-NET exam admitted to Ph.D. programme in recognized university or research institution.",
          "Apply on UGC Canara Bank scholarship portal with JRF Award Letter.",
          "https://ugcnet.nta.ac.in", feat=1)

    add_s("Prime Minister's Research Fellowship (PMRF)",
          "Ministry of Education, Govt. of India",
          "National Government", "PhD", "Ph.D. at IITs, IISc, IISERs, NITs, Central Universities", "All India", "All",
          80.0, 99999999, "Any", "₹70,000 to ₹80,000 per month + ₹2,00,000 annual research grant", "2026-11-15",
          ["B.Tech/M.Tech/M.Sc Degree", "GATE/JAM/NET score", "Ph.D. Admission Letter at PMRF Granting Institute", "Research Proposal"],
          "Highest tier research fellowship for top engineering/science students admitted to Ph.D. programs in premier institutions with CGPA >= 8.0 or qualifying GATE scores.",
          "Nomination through participating IIT/IISc portal.",
          "https://pmrf.in", feat=1, status="Upcoming")

    add_s("Dr. Ambedkar Post-Matric Scholarship for EBC Students",
          "Ministry of Social Justice and Empowerment, Govt. of India",
          "National Government", "Undergraduate", "Post-Matric, Higher Secondary, Diploma, Degree, PG", "All India", "EWS, General",
          50.0, 250000, "Any", "Tuition fees reimbursement + maintenance allowance up to ₹9,000/year", "2026-12-05",
          ["Income Certificate (EBC)", "Previous Year Marksheet", "Aadhaar Card", "College Fee Structure"],
          "Economically Backward Class (General category students with low family income) studying post-matric courses. Income limit ₹2.5 Lakh.",
          "Submit online application via NSP or State Social Welfare Portal.",
          "https://scholarships.gov.in")

    add_s("National Fellowship for Persons with Disabilities (NFPwD)",
          "Department of Empowerment of Persons with Disabilities, Govt. of India",
          "Disability", "PhD", "M.Phil, Ph.D. in any recognized Indian University", "All India", "All",
          50.0, 99999999, "Any", "₹37,000/month (JRF) + ₹42,000/month (SRF) + ₹3,000/month escort allowance + HRA", "2026-12-15",
          ["Unique Disability ID (UDID) Card", "Disability Certificate (Min 40%)", "Ph.D. Registration Proof", "Postgraduate Degree"],
          "Students with benchmark disabilities (minimum 40%) enrolled in full-time Ph.D. programs across India. 200 slots every year.",
          "Apply through UGC Canara Bank fellowship portal or DEPwD official link.",
          "https://www.ugc.gov.in", is_dis=1, feat=1)

    add_s("National Overseas Scholarship for SC Candidates",
          "Ministry of Social Justice and Empowerment, Govt. of India",
          "National Government", "Postgraduate", "Master's and Ph.D. abroad in Top 500 QS World Ranking Universities", "All India", "SC",
          60.0, 800000, "Any", "Full international tuition fee + USD 15,400/year living allowance + airfare", "2026-05-31",
          ["Caste Certificate (SC)", "Foreign University Unconditional Offer Letter", "Income Certificate", "Passport", "Degree Marksheets"],
          "Low-income SC students possessing unconditional admission in top 500 foreign universities for Master's or Ph.D. Family income below ₹8 Lakh.",
          "Online through nosmsje.gov.in portal.",
          "https://nosmsje.gov.in", status="Closed")

    add_s("National Fellowship for Scheduled Caste Students (NFSC)",
          "Ministry of Social Justice and Empowerment, Govt. of India",
          "National Government", "PhD", "M.Phil, Ph.D. in Science, Humanities, Engineering, Medical", "All India", "SC",
          55.0, 99999999, "Any", "₹37,000 to ₹42,000/month + contingency grant", "2026-12-15",
          ["Caste Certificate (SC)", "UGC-NET / CSIR-NET Score", "Ph.D. Joining Report", "Aadhaar Card"],
          "SC candidates who have qualified UGC-NET or CSIR-NET and registered for regular Ph.D. 2,000 fellowships awarded annually.",
          "Automatic selection based on NET examination merit list published by UGC/NTA.",
          "https://www.ugc.gov.in")

    add_s("National Fellowship for Other Backward Classes (NFOBC)",
          "Ministry of Social Justice and Empowerment, Govt. of India",
          "National Government", "PhD", "M.Phil, Ph.D. in any recognized institution", "All India", "OBC",
          55.0, 800000, "Any", "₹37,000/month (first 2 years) then ₹42,000/month + HRA", "2026-12-15",
          ["OBC Non-Creamy Layer Certificate", "NET Result Card", "Ph.D. Enrolment Proof", "Aadhaar Card"],
          "OBC candidates belonging to Non-Creamy Layer pursuing full-time Ph.D. who appeared in UGC-NET / CSIR-NET.",
          "Selected from candidates qualifying UGC-NET under OBC category.",
          "https://www.ugc.gov.in")

    add_s("ICMR Junior Research Fellowship",
          "Indian Council of Medical Research (ICMR)",
          "National Government", "PhD", "Biomedical Sciences, Life Sciences, Genetics, Microbiology, Biochemistry", "All India", "All",
          55.0, 99999999, "Any", "₹37,000/month + HRA + ₹20,000 annual contingency", "2026-11-20",
          ["ICMR-JRF Scorecard", "Master Degree Certificate (M.Sc/MA)", "Ph.D. Enrolment Certificate"],
          "Postgraduate degree holders in life/social sciences who clear the ICMR-JRF entrance examination. Age limit 28 years.",
          "Apply through PGIMER Chandigarh examination portal for ICMR.",
          "https://main.icmr.nic.in")

    add_s("ICAR National Talent Scholarship (UG)",
          "Indian Council of Agricultural Research (ICAR)",
          "National Government", "Undergraduate", "B.Sc (Hons) Agriculture, Horticulture, Forestry, Fisheries, Dairy Tech", "All India", "All",
          60.0, 99999999, "Any", "₹3,000 per month (₹36,000 per year)", "2026-12-10",
          ["ICAR AIEEA Entrance Scorecard", "College Allotment Letter outside Domicile State", "Class 12 Marksheet"],
          "Students admitted through ICAR all-India competitive examination into agricultural universities situated outside their home state.",
          "Disbursed through respective state agricultural universities via ICAR portal.",
          "https://icar.org.in")

    add_s("ICAR National Talent Scholarship (PG)",
          "Indian Council of Agricultural Research (ICAR)",
          "National Government", "Postgraduate", "M.Sc (Agri), M.V.Sc, M.Tech (Agri Engg)", "All India", "All",
          60.0, 99999999, "Any", "₹5,000 per month (₹60,000 per year)", "2026-12-10",
          ["ICAR AIEEA-PG Scorecard", "Allotment Letter outside Domicile State", "UG Degree Marksheet"],
          "Master's students admitted to agricultural universities outside their home state through ICAR entrance test.",
          "Online through ICAR portal.",
          "https://icar.org.in")

    add_s("Financial Assistance for Education of Wards of Beedi/Cine/IOMC Workers (Pre-Matric)",
          "Ministry of Labour and Employment, Govt. of India",
          "National Government", "School", "Class 1 to Class 10", "All India", "All",
          40.0, 120000, "Any", "₹1,000 to ₹3,000 per annum + uniform support", "2026-11-30",
          ["Worker Identity Card issued by Labour Welfare Commissioner", "School Bonafide", "Bank Passbook", "Aadhaar Card"],
          "Children of workers engaged in Beedi, Iron Ore/Manganese/Chrome mines, or Cine industry for at least 6 months. Monthly wage < ₹10,000.",
          "Apply on NSP under Ministry of Labour and Employment.",
          "https://scholarships.gov.in")

    add_s("Financial Assistance for Education of Wards of Beedi/Cine Workers (Post-Matric)",
          "Ministry of Labour and Employment, Govt. of India",
          "National Government", "Undergraduate", "Class 11, 12, Degree, Professional Courses, Engineering, Medical", "All India", "All",
          45.0, 120000, "Any", "₹3,000 to ₹25,000 per annum depending on course level", "2026-11-30",
          ["Worker Identity Card / Welfare Fund ID", "College Admission Receipt", "Previous Exam Marksheet", "Aadhaar Card"],
          "Children of Beedi/Cine/Mining laborers pursuing higher secondary, degree, or professional degree programs.",
          "Apply on NSP under Ministry of Labour and Employment.",
          "https://scholarships.gov.in")

    add_s("Post-Doctoral Fellowship for Women (UGC)",
          "University Grants Commission (UGC)",
          "Girls Education", "PhD", "Post-Doctoral Research in Sciences, Engineering, Humanities, Social Sciences", "All India", "All",
          55.0, 99999999, "Female", "₹47,000 to ₹54,000 per month + ₹50,000 annual contingency", "2026-11-15",
          ["Ph.D. Award Degree", "Research Proposal", "Host Institution Consent Letter", "List of Publications"],
          "Unemployed women candidates holding a Ph.D. degree who wish to pursue advanced independent post-doctoral research. Upper age limit 55 years.",
          "Apply through UGC online portal.",
          "https://www.ugc.gov.in", is_girls=1)

    add_s("Savitribai Jyotirao Phule Fellowship for Single Girl Child (SJSGC)",
          "University Grants Commission (UGC)",
          "Girls Education", "PhD", "Ph.D. in any stream (Full-Time)", "All India", "All",
          55.0, 99999999, "Female", "₹37,000/month (JRF) + ₹42,000/month (SRF) + HRA", "2026-12-10",
          ["Single Girl Child Notarized Affidavit", "Ph.D. Enrolment Letter", "Master Degree Marksheet", "Aadhaar Card"],
          "Fellowship exclusively for single girl children who have taken admission in regular Ph.D. programs in recognized universities. No upper income ceiling.",
          "Apply on UGC portal under SJSGC scheme tab.",
          "https://www.ugc.gov.in", is_girls=1, feat=1)

    add_s("Central Sector Interest Subsidy Scheme (CSIS) on Education Loans",
          "Department of Higher Education, Ministry of Education",
          "National Government", "Undergraduate", "Approved Professional and Technical Courses in India", "All India", "All",
          50.0, 450000, "Any", "100% full interest subsidy during moratorium period (course period + 1 year)", "2026-12-31",
          ["Education Loan Sanction Letter from Scheduled Bank", "Income Certificate (< ₹4.5L)", "College Bonafide", "Aadhaar Card"],
          "Students from economically weaker sections pursuing professional/technical degree who have availed education loans under IBA model scheme.",
          "Disbursed through Canara Bank (nodal bank) directly to student's loan account.",
          "https://www.education.gov.in")

    add_s("Top Class Education Scheme for SC Students in Premier Institutions",
          "Ministry of Social Justice and Empowerment, Govt. of India",
          "National Government", "Undergraduate", "Degree at IITs, IIMs, NITs, AIIMS, NLS, IIITs, NID", "All India", "SC",
          60.0, 800000, "Any", "Full tuition fee + ₹86,000 living expenses/year + ₹45,000 computer grant + ₹7,000 books", "2026-12-15",
          ["Admission Letter to Notified Premier Institute", "SC Caste Certificate", "Income Certificate (< ₹8L)", "Aadhaar Card"],
          "SC students admitted into notified premier institutions (IITs, IIMs, NITs, AIIMS, NLS, etc.). Annual family income under ₹8 Lakh.",
          "Apply on NSP under Ministry of Social Justice Top Class Scheme.",
          "https://scholarships.gov.in", feat=1)

    # Continue generating all other categories...
    print("Added 35 National Government Scholarships.")

build_scholarships()
