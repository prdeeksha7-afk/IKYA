import json
import sqlite3
import datetime
from config import Config
from database import get_db

def generate_all_scholarships():
    items = []
    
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
          "School", "Class 9, Class 10", "All India", "SC",
          45.0, 250000, "Any", "₹3,500 to ₹7,000 per annum + book grant", "2026-11-25",
          ["Aadhaar Card", "Caste Certificate", "Income Certificate", "Class 8/9 Marks Sheet", "Bank Account Details"],
          "Students belonging to SC community studying in Class 9 or 10 in a recognized school. Annual family income within ₹2.50 Lakh.",
          "Online through state scholarship portals or NSP. Forwarded by head of school.",
          "https://scholarships.gov.in")

    add_s("Pre-Matric Scholarship for ST Students (Classes 9 and 10)",
          "Ministry of Tribal Affairs, Govt. of India",
          "School", "Class 9, Class 10", "All India", "ST",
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
          "School", "Class 1 to Class 10", "All India", "All",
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

    # =========================================================================
    # PART 2: STATE GOVERNMENT SCHOLARSHIPS (70 SCHEMES ACROSS STATES)
    # =========================================================================
    # --- Karnataka (12) ---
    add_s("Karnataka State Scholarship Portal (SSP) Post-Matric SC/ST Welfare",
          "Social Welfare Department, Government of Karnataka",
          "State Government", "Undergraduate", "All Post-Matric, PUC, ITI, Diploma, Degree, Engineering, Medical, PG", "Karnataka", "SC, ST",
          40.0, 250000, "Any", "Full college tuition fee reimbursement + ₹1,500/month hostel/day-scholar allowance", "2026-12-31",
          ["Aadhaar Card", "RD Caste & Income Certificate Number", "SSLC Marks Card", "College Registration Number", "Hostel Details (e-Attestation)"],
          "Karnataka domicile students belonging to SC/ST categories enrolled in post-matric courses in recognized colleges in Karnataka. Family income within ₹2.50 Lakh.",
          "Apply on Karnataka SSP portal (ssp.postmatric.karnataka.gov.in) with Kutumba ID and RD certificate numbers.",
          "https://ssp.postmatric.karnataka.gov.in", feat=1)

    add_s("Karnataka SSP Post-Matric Backward Classes Welfare (BCWD)",
          "Backward Classes Welfare Department, Government of Karnataka",
          "State Government", "Undergraduate", "PUC, Diploma, Degree, Engineering, Medical, MBA, PG Courses", "Karnataka", "OBC",
          50.0, 250000, "Any", "Fee Concession + ₹1,000 to ₹1,500 monthly stipend", "2026-12-31",
          ["Aadhaar Card", "RD Income/Caste Certificate (Category 1, 2A, 2B, 3A, 3B)", "College Admission Receipt", "Kutumba ID"],
          "Karnataka OBC students (Category 1, 2A, 2B, 3A, 3B) studying post-matriculation courses. Income ceiling ₹2.50 Lakh.",
          "Apply via SSP Karnataka portal using verified e-Attestation documents.",
          "https://ssp.postmatric.karnataka.gov.in", feat=1)

    add_s("Karnataka SSP Post-Matric Minority Welfare (MWD)",
          "Minorities Welfare Department, Government of Karnataka",
          "State Government", "Undergraduate", "PUC, Degree, Engineering, Medical, Law, PG", "Karnataka", "All",
          50.0, 200000, "Any", "Fee concession + maintenance allowance up to ₹10,000/year", "2026-12-31",
          ["Minority Certificate (Muslim/Christian/Jain/Sikh/Buddhist/Parsi)", "Income Certificate (RD Number)", "Aadhaar Card", "Fee Receipt"],
          "Domiciled in Karnataka belonging to religious minorities studying in post-matric courses with minimum 50% marks in previous qualifying exam.",
          "Apply online at ssp.postmatric.karnataka.gov.in.",
          "https://ssp.postmatric.karnataka.gov.in", is_min=1, feat=1)

    add_s("Karnataka Vidyasiri - Food & Accommodation Scheme",
          "Backward Classes Welfare Department, Government of Karnataka",
          "State Government", "Undergraduate", "Post-Matric, ITI, Diploma, Degree, PG", "Karnataka", "OBC, SC, ST",
          45.0, 250000, "Any", "₹1,500 per month for 10 months (₹15,000 per year) directly to student bank account", "2026-12-15",
          ["Aadhaar Card", "Proof of Residence > 5km from College", "Rental Agreement / Private PG proof", "Income & Caste Certificate"],
          "Students from rural/outside areas not accommodated in government hostels studying in college located more than 5 km away from hometown.",
          "Register through Karnataka SSP portal and opt for Vidyasiri / Food & Accommodation benefit.",
          "https://bcwd.karnataka.gov.in", feat=1)

    add_s("Karnataka Brahmin Development Board - Chanakya Scholarship",
          "Karnataka State Brahmin Development Board",
          "State Government", "Undergraduate", "PUC, Degree, Engineering, Medical, CA, CS, PG", "Karnataka", "General, EWS",
          60.0, 300000, "Any", "₹15,000 to ₹25,000 per annum", "2026-11-30",
          ["Brahmin Community Certificate", "EWS / Income Certificate", "Marks Card", "College Fee Receipt", "Aadhaar Card"],
          "Economically weak Brahmin students domiciled in Karnataka pursuing higher education courses. Family income below ₹3.00 Lakh.",
          "Apply on the official portal of KSBD Board (ksbdb.karnataka.gov.in).",
          "https://ksbdb.karnataka.gov.in")

    add_s("Karnataka Arya Vysya Board - Vasavi Vidya Nidhi Scheme",
          "Karnataka Arya Vysya Community Development Corporation (KAVCDC)",
          "State Government", "Undergraduate", "PUC, ITI, Diploma, Degree, Engineering, Medical, PG", "Karnataka", "General, EWS",
          55.0, 300000, "Any", "Up to ₹20,000 per annum", "2026-11-20",
          ["Community Certificate", "Income Certificate", "Marks Card", "College Bonafide", "Aadhaar Card"],
          "Students belonging to Arya Vysya community with Karnataka domicile. Family income under ₹3 Lakh.",
          "Apply online at kavcdc.karnataka.gov.in portal.",
          "https://kavcdc.karnataka.gov.in")

    add_s("Karnataka D. Devaraj Urs Foreign Fellowship",
          "Backward Classes Welfare Department, Government of Karnataka",
          "State Government", "Postgraduate", "Master's & Ph.D. in Top 500 QS World Ranking Universities Abroad", "Karnataka", "OBC",
          60.0, 1000000, "Any", "Up to ₹20,00,000 per annum for tuition & living abroad", "2026-06-30",
          ["Foreign University Admission Letter", "OBC Caste Certificate", "Income Certificate", "Passport", "Degree Marksheet"],
          "Meritorious Karnataka OBC students pursuing postgraduate or doctoral studies abroad in top 500 universities. Family income <= ₹10 Lakh.",
          "Apply on Karnataka BCWD portal (bcwd.karnataka.gov.in).",
          "https://bcwd.karnataka.gov.in", status="Closed")

    add_s("Karnataka Kittur Rani Chennamma Award for PUC Girls",
          "Department of Pre-University Education, Karnataka",
          "Girls Education", "PUC", "1st PUC and 2nd PUC (Arts, Commerce, Science)", "Karnataka", "All",
          70.0, 200000, "Female", "₹10,000 one-time merit award", "2026-11-25",
          ["SSLC Marks Card (70%+)", "Govt/Aided PU College Admission Proof", "Income Certificate", "Aadhaar Card"],
          "Meritorious girl students studying in Government or Aided PU colleges in Karnataka with family income below ₹2 Lakh.",
          "Nomination submitted by college principal to DDPU office.",
          "https://pue.karnataka.gov.in", is_girls=1)

    add_s("Karnataka Sir M. Visvesvaraya Technical Scholarship",
          "Department of Technical Education, Government of Karnataka",
          "State Government", "Engineering", "B.Tech, B.E in VTU Affiliated Colleges", "Karnataka", "All",
          75.0, 400000, "Any", "₹25,000 per annum", "2026-12-10",
          ["KCET Rank Card", "12th Science Marks Card", "College Bonafide", "Income Certificate", "Aadhaar Card"],
          "Students securing top ranks in Karnataka CET admitted to engineering degree courses with family income under ₹4 Lakh.",
          "Apply through DTE Karnataka portal or VTU student portal.",
          "https://dte.karnataka.gov.in")

    add_s("Karnataka Pre-Matric Scholarship for SC/ST (Classes 1 to 8)",
          "Social Welfare Department, Government of Karnataka",
          "School", "Class 1 to Class 8", "Karnataka", "SC, ST",
          40.0, 200000, "Any", "₹2,000 to ₹4,000 per annum + uniform & textbook support", "2026-11-20",
          ["SATS (Student Achievement Tracking System) ID", "Caste & Income RD Number", "School Bonafide"],
          "SC/ST students studying in Classes 1 to 8 in recognized schools in Karnataka. Direct DBT to parent/student account.",
          "Processed via SATS Karnataka portal through school headmaster.",
          "https://ssp.karnataka.gov.in")

    add_s("Karnataka Dr. B.R. Ambedkar Prize Money Scheme for Meritorious Students",
          "Social Welfare Department, Government of Karnataka",
          "State Government", "Undergraduate", "SSLC, PUC, Degree, PG First Class Passouts", "Karnataka", "SC, ST",
          60.0, 99999999, "Any", "₹20,000 to ₹35,000 one-time cash incentive", "2026-12-31",
          ["Marks Card showing First Class at 1st attempt", "SC/ST Certificate", "Bank Passbook", "Aadhaar Card"],
          "SC/ST students who pass SSLC, PUC, Degree, or PG with First Class in first attempt.",
          "Apply online on swdservices.karnataka.gov.in.",
          "https://sw.kar.nic.in")

    add_s("Karnataka Maralu Vokkalu / Fisherman Children Education Assistance",
          "Department of Fisheries, Government of Karnataka",
          "State Government", "Undergraduate", "School, PUC, Degree, Engineering, Medicine, Post-Graduation", "Karnataka", "All",
          50.0, 250000, "Any", "₹3,000 to ₹15,000 per year", "2026-11-30",
          ["Fisherman Family Identity Card / Fisheries Department Certificate", "Marks Card", "College Fee Receipt"],
          "Children of active traditional fishermen and fish workers in coastal and inland Karnataka.",
          "Apply via Karnataka SSP portal choosing Fisheries Department.",
          "https://ssp.postmatric.karnataka.gov.in")

    # --- Maharashtra (8) ---
    add_s("Rajarshi Chhatrapati Shahu Maharaj Shikshan Shulkh Shishyavrutti Yojna (EBC)",
          "Directorate of Higher Education, Government of Maharashtra",
          "State Government", "Undergraduate", "Degree, Engineering, Medical, Agriculture, Professional Courses", "Maharashtra", "General, EWS, OBC",
          50.0, 800000, "Any", "50% tuition and exam fee reimbursement for general, 100% for income < 2.5L", "2026-12-15",
          ["Maharashtra Domicile Certificate", "Tahshildar Income Certificate", "CAP Allotment Letter", "Aadhaar Card", "Marksheet"],
          "Students admitted through Centralized Admission Process (CAP) in approved degree/diploma courses in Maharashtra. Family income under ₹8 Lakh.",
          "Apply on MahaDBT portal (mahadbt.maharashtra.gov.in).",
          "https://mahadbt.maharashtra.gov.in", feat=1)

    add_s("Dr. Panjabrao Deshmukh Vasatgruh Nirvah Bhatta Yojna",
          "Directorate of Technical Education, Maharashtra",
          "State Government", "Undergraduate", "Engineering, Pharmacy, Architecture, Hotel Management", "Maharashtra", "All",
          50.0, 800000, "Any", "₹20,000 to ₹30,000 per year hostel maintenance allowance", "2026-12-20",
          ["Hostel Certificate / Registered Rent Agreement", "Parents Registered Labor/Farmer Certificate", "Income Certificate", "CAP Allotment Letter"],
          "Children of registered small landholders/farmers and agricultural laborers admitted to professional courses in non-home cities.",
          "Register and apply on MahaDBT under Technical Education schemes.",
          "https://mahadbt.maharashtra.gov.in")

    add_s("MahaDBT Post-Matric Tuition Fee and Examination Fee for Tribal Students",
          "Tribal Development Department, Maharashtra",
          "State Government", "Undergraduate", "All Post-Matric Courses, ITI, Degree, Engineering, MBBS", "Maharashtra", "ST",
          40.0, 250000, "Any", "100% tuition fee and exam fee waiver + monthly sustenance allowance", "2026-12-31",
          ["Tribe Validity Certificate", "Tahshildar Income Certificate", "Marksheet", "College Admission Receipt"],
          "Scheduled Tribe students of Maharashtra with valid Tribe Validity Certificate enrolled in recognized post-matric education.",
          "Apply on MahaDBT portal under Tribal Development Department.",
          "https://mahadbt.maharashtra.gov.in")

    add_s("MahaDBT Post-Matric Scholarship for OBC Students",
          "VJNT, OBC and SBC Welfare Department, Maharashtra",
          "State Government", "Undergraduate", "Degree, Diploma, Arts, Commerce, Science, Engineering", "Maharashtra", "OBC",
          50.0, 150000, "Any", "Tuition fee reimbursement + maintenance allowance up to ₹8,000/year", "2026-12-20",
          ["OBC Caste Certificate", "Non-Creamy Layer Certificate", "Income Certificate", "Admission Receipt"],
          "OBC students of Maharashtra studying in government-recognized institutions with annual family income up to ₹1.50 Lakh.",
          "Apply on MahaDBT portal under VJNT, OBC & SBC Welfare.",
          "https://mahadbt.maharashtra.gov.in")

    add_s("Savitribai Phule Scholarship for VJNT and SBC Girl Students",
          "Social Justice and Special Assistance Department, Maharashtra",
          "Girls Education", "School", "Class 5 to Class 10", "Maharashtra", "OBC",
          45.0, 99999999, "Female", "₹1,000 to ₹1,500 per annum", "2026-11-30",
          ["VJNT / SBC Caste Certificate", "School Enrollment Certificate", "Aadhaar Card", "Bank Passbook"],
          "Girl students belonging to Nomadic Tribes (VJNT) and Special Backward Classes studying in Classes 5 to 10. No income limit.",
          "Apply through the school headmaster on MahaDBT portal.",
          "https://mahadbt.maharashtra.gov.in", is_girls=1)

    add_s("State Minority Scholarship for Higher and Professional Education (Maharashtra)",
          "Minority Development Department, Maharashtra",
          "State Government", "Undergraduate", "Medical, Engineering, Architecture, Pharmacy, Law, Degree", "Maharashtra", "All",
          50.0, 800000, "Any", "Up to ₹50,000 per annum or total tuition fees", "2026-12-15",
          ["Minority Declaration / Certificate", "Maharashtra Domicile", "Income Certificate (< ₹8L)", "Marksheet", "Fee Receipt"],
          "Students from notified minority communities domiciled in Maharashtra pursuing higher professional degree courses. Income <= ₹8 Lakh.",
          "Apply online at mahadbt.maharashtra.gov.in.",
          "https://mahadbt.maharashtra.gov.in", is_min=1)

    add_s("Government Vidyaniketan Scholarship (Maharashtra)",
          "Directorate of Higher Education, Maharashtra",
          "State Government", "Undergraduate", "B.A, B.Sc, B.Com in Government Colleges", "Maharashtra", "All",
          60.0, 99999999, "Any", "₹1,000 per month + free hostel facility", "2026-11-15",
          ["Vidyaniketan Passing Certificate", "Class 10 / 12 Marksheet", "College Admission Proof"],
          "Students who passed Class 10 from Government Vidyaniketan schools in Maharashtra and enrolled in degree courses.",
          "Apply via MahaDBT portal.",
          "https://mahadbt.maharashtra.gov.in")

    add_s("Vasantrao Naik Shikshan Shulk Pratikurti Yojana",
          "VJNT, OBC and SBC Welfare Department, Maharashtra",
          "State Government", "Undergraduate", "Degree, Diploma, Polytechnic, Technical Education", "Maharashtra", "OBC",
          50.0, 800000, "Any", "Full reimbursement of tuition fees & examination fees", "2026-12-25",
          ["VJNT Caste Certificate", "Tahshildar Income Proof", "CAP Allotment Letter", "Aadhaar Card"],
          "Students belonging to Vimukta Jatis and Nomadic Tribes admitted to professional degree/diploma courses through CAP.",
          "Apply on MahaDBT portal.",
          "https://mahadbt.maharashtra.gov.in")

    # --- Tamil Nadu (8) ---
    add_s("Moovalur Ramamirtham Ammaiyar Higher Education Assurance (Pudhumai Penn)",
          "Social Welfare and Women Empowerment Department, Govt. of Tamil Nadu",
          "Girls Education", "Undergraduate", "Degree, Diploma, Engineering, Medical, ITI", "Tamil Nadu", "All",
          40.0, 99999999, "Female", "₹1,000 per month (₹12,000 per annum) directly credited to student's bank account", "2026-12-31",
          ["Govt School Study Certificate (Classes 6 to 12 in TN Govt Schools)", "College Bonafide Certificate", "Aadhaar Card", "Bank Passbook"],
          "Girl students who studied from Class 6 to 12 in Tamil Nadu Government schools and enrolled in undergraduate degree/diploma courses.",
          "Apply through college nodal officer on penkalvi.tn.gov.in portal.",
          "https://penkalvi.tn.gov.in", is_girls=1, feat=1)

    add_s("Tamil Nadu Free Education Scheme for First Generation Graduates",
          "Higher Education Department, Government of Tamil Nadu",
          "State Government", "Engineering", "B.E, B.Tech in Anna University / Government / Aided / Self-Financing Engineering Colleges", "Tamil Nadu", "All",
          50.0, 99999999, "Any", "Complete tuition fee waiver (up to ₹25,000 to ₹40,000/year)", "2026-11-30",
          ["First Graduate Certificate from Tahshildar", "No-Graduate Joint Declaration from Family", "TNEA Counseling Allotment Order", "Aadhaar Card"],
          "First member of the entire family to enter graduation/professional degree in recognized college through TNEA counseling.",
          "Submit First Graduate Certificate during TNEA counseling and college admission.",
          "https://tneaonline.org", feat=1)

    add_s("Tamil Nadu Post-Matric Scholarship for BC/MBC/DNC Students",
          "BC, MBC & Minorities Welfare Department, Tamil Nadu",
          "State Government", "Undergraduate", "Arts, Science, Commerce, Engineering, Polytechnic, Medical", "Tamil Nadu", "OBC",
          45.0, 250000, "Any", "Tuition fee waiver + maintenance grant up to ₹7,000/year", "2026-12-15",
          ["BC/MBC/DNC Community Certificate", "Income Certificate from Tahshildar", "Class 12 Marksheet", "Aadhaar Card"],
          "Students belonging to Backward Classes, Most Backward Classes and Denotified Communities studying in recognized colleges. Income <= ₹2.50 Lakh.",
          "Apply through college scholarship clerk via TN e-Scholarship portal.",
          "https://bcmbcmw.tn.gov.in")

    add_s("Tamil Nadu Chief Minister’s Uzhavar Pathukappu Thittam (Farmers' Wards)",
          "Revenue and Disaster Management Department, Tamil Nadu",
          "State Government", "Undergraduate", "School (10th/12th), ITI, Polytechnic, Degree, Professional Courses", "Tamil Nadu", "All",
          40.0, 150000, "Any", "₹1,250 to ₹6,000 per year educational assistance", "2026-11-30",
          ["Uzhavar Pathukappu Scheme Member Card", "Relationship Proof", "College Bonafide", "Bank Details"],
          "Children of registered farmers and agricultural laborers enrolled under Tamil Nadu Agricultural Labourers - Farmers Social Security Scheme.",
          "Apply at Taluk Tahshildar office / e-Seva centers.",
          "https://edistricts.tn.gov.in")

    add_s("Tamil Nadu Perarignar Anna Memorial Scholarship",
          "Higher Education Department, Government of Tamil Nadu",
          "State Government", "Undergraduate", "B.A, B.Sc, B.Com, B.E, MBBS in Tamil Nadu", "Tamil Nadu", "All",
          70.0, 99999999, "Any", "₹9,000 per annum for entire course duration", "2026-11-20",
          ["Class 12 District Merit List Certificate", "College Admission Proof", "Bank Details"],
          "Awarded to the top boy and top girl student in each revenue district in the Higher Secondary examination pursuing degree courses.",
          "Directly selected based on HSE board marks by Directorate of Collegiate Education.",
          "https://www.tndce.tn.gov.in")

    add_s("Tamil Nadu Annal Ambedkar Memorial Award for SC/ST Toppers",
          "Adi Dravidar and Tribal Welfare Department, Tamil Nadu",
          "State Government", "Undergraduate", "Post-Matric Degree, Professional Degrees", "Tamil Nadu", "SC, ST",
          70.0, 99999999, "Any", "₹15,000 to ₹50,000 cash prize", "2026-12-10",
          ["Class 12 Public Exam Marksheet", "SC/ST Community Certificate", "Bank Account Details"],
          "Awarded to SC and ST students who secure the highest marks at the district and state level in +2 public examinations.",
          "Selected automatically by the Adi Dravidar and Tribal Welfare Department.",
          "https://adw.tn.gov.in")

    add_s("Tamil Nadu Chief Minister’s Merit Award for SC/ST in Higher Secondary",
          "Adi Dravidar and Tribal Welfare Department, Tamil Nadu",
          "State Government", "School", "Class 11 and Class 12", "Tamil Nadu", "SC, ST",
          65.0, 99999999, "Any", "₹3,000 per annum for 2 years", "2026-11-15",
          ["10th / SSLC Marksheet with 65%+", "SC/ST Certificate", "School Bonafide"],
          "SC/ST students who secured top ranks in Class 10 board exams and enrolled in higher secondary education.",
          "Processed through respective Chief Educational Officers (CEO).",
          "https://adw.tn.gov.in")

    add_s("Tamil Nadu Thanthai Periyar Memorial Award for Polytechnic Students",
          "Directorate of Technical Education, Tamil Nadu",
          "State Government", "Diploma", "Polytechnic Diploma in Engineering (All Branches)", "Tamil Nadu", "OBC",
          70.0, 99999999, "Any", "₹10,000 per annum", "2026-11-20",
          ["Diploma 1st Year / SSLC Marksheet", "BC/MBC Community Certificate", "Polytechnic Bonafide"],
          "Top scoring BC/MBC students in each polytechnic college in Tamil Nadu.",
          "Nominated by the principal of the polytechnic to DOTE Chennai.",
          "https://www.dote.tn.gov.in")

    # --- Kerala (6) ---
    add_s("Kerala E-Grantz Post-Matric Scholarship",
          "Scheduled Castes and Scheduled Tribes Development Department, Kerala",
          "State Government", "Undergraduate", "Post-Matric, ITI, Degree, PG, Medical, Engineering", "Kerala", "SC, ST, OBC",
          45.0, 250000, "Any", "Full educational expenses + monthly pocket money & hostel fees", "2026-12-31",
          ["Kerala Domicile Proof", "Caste Certificate", "Income Certificate", "Admission Slip", "Aadhaar Card"],
          "Kerala domicile students belonging to SC, ST, OEC, and low-income OBC communities enrolled in post-matric recognized institutions.",
          "Apply online at egrantz.kerala.gov.in.",
          "https://egrantz.kerala.gov.in", feat=1)

    add_s("Kerala Suvarna Jubilee Merit Scholarship",
          "Directorate of Collegiate Education (DCE), Government of Kerala",
          "State Government", "Undergraduate", "1st year Degree, PG in Govt/Aided Arts & Science Colleges", "Kerala", "All",
          50.0, 100000, "Any", "₹10,000 per annum for 3 years (Degree) or 2 years (PG)", "2026-11-25",
          ["BPL Ration Card / Village Officer Income Certificate", "Class 12 Marks Card", "College ID Card", "Bank Passbook"],
          "Students belonging to BPL (Below Poverty Line) families studying in 1st year of regular degree or PG in government/aided colleges in Kerala.",
          "Apply on Kerala DCE scholarship portal (dcescholarship.kerala.gov.in).",
          "http://www.dcescholarship.kerala.gov.in")

    add_s("Kerala DCE Blind/PH Scholarship",
          "Directorate of Collegiate Education (DCE), Kerala",
          "Disability", "Undergraduate", "Degree, PG, Professional Courses", "Kerala", "All",
          40.0, 250000, "Any", "₹4,000 to ₹8,000 per year + hostel fee assistance", "2026-11-25",
          ["Disability Certificate (Min 40%)", "College Admission Proof", "Income Certificate"],
          "Blind/Physically Handicapped/Deaf students studying in Govt/Aided Arts & Science colleges or professional colleges in Kerala.",
          "Apply online at dcescholarship.kerala.gov.in.",
          "http://www.dcescholarship.kerala.gov.in", is_dis=1)

    add_s("Kerala District Merit Scholarship (DMS)",
          "Directorate of Collegiate Education (DCE), Kerala",
          "State Government", "PUC", "Higher Secondary (+1, +2), VHSE", "Kerala", "All",
          75.0, 99999999, "Any", "₹4,000 per annum for 2 years", "2026-11-20",
          ["SSLC Marksheet with top grade/marks", "School Bonafide Certificate", "Aadhaar Card"],
          "Students who achieved highest marks in SSLC in their revenue district pursuing higher secondary education in Kerala.",
          "Apply on Kerala DCE portal.",
          "http://www.dcescholarship.kerala.gov.in")

    add_s("Kerala Muslim Girls Scholarship (Paloli Committee Scheme)",
          "Directorate of Minority Welfare, Government of Kerala",
          "Girls Education", "Undergraduate", "Degree, PG, Professional Courses (B.Tech, MBBS, BDS, Nursing)", "Kerala", "All",
          50.0, 800000, "Female", "₹5,000/yr for Degree, ₹6,000/yr for PG, ₹13,000/yr for Hostel", "2026-12-10",
          ["Minority Certificate (Muslim/Latin Christian)", "Income Certificate (< ₹8L)", "College Bonafide", "Marksheet"],
          "Muslim/Latin Christian girl students domiciled in Kerala studying in recognized degree/PG/professional colleges. BPL candidates prioritized.",
          "Apply online at minoritywelfare.kerala.gov.in.",
          "https://minoritywelfare.kerala.gov.in", is_min=1, is_girls=1)

    add_s("Kerala Prof. Joseph Mundassery Scholarship for Minorities",
          "Directorate of Minority Welfare, Government of Kerala",
          "State Government", "School", "SSLC, Plus Two, VHSE Full A+ Holders", "Kerala", "All",
          85.0, 800000, "Any", "₹10,000 to ₹15,000 one-time award", "2026-11-20",
          ["Marksheet showing Full A+ (or 85%+)", "Minority Certificate", "Income Certificate (< ₹8L)", "Aadhaar Card"],
          "Students belonging to minority communities in Kerala who secured Full A+ in SSLC, Plus Two, or VHSE examinations.",
          "Apply on Directorate of Minority Welfare Kerala portal.",
          "https://minoritywelfare.kerala.gov.in", is_min=1)

    # --- Andhra Pradesh & Telangana (8) ---
    add_s("Andhra Pradesh Jagananna Vidya Deevena (RTF)",
          "Higher Education Department, Government of Andhra Pradesh",
          "State Government", "Undergraduate", "Polytechnic, ITI, Degree, Engineering, Medicine, PG", "Andhra Pradesh", "All",
          40.0, 250000, "Any", "100% full fee reimbursement directly to mother's bank account", "2026-12-31",
          ["Rice Card / BPL Card", "Mother & Student Aadhaar", "Income Certificate", "College Admission Proof", "Attendance Report (Min 75%)"],
          "Students of SC, ST, BC, EBC, Minority, Kapu and Differently Abled categories domiciled in AP. 75% college attendance is mandatory.",
          "Registered through Village/Ward Secretariat via JnanaBhumi portal.",
          "https://jnanabhumi.ap.gov.in", feat=1)

    add_s("Andhra Pradesh Jagananna Vasathi Deevena (Hostel & Mess)",
          "Higher Education Department, Government of Andhra Pradesh",
          "State Government", "Undergraduate", "ITI, Polytechnic, Degree, Engineering, Medicine, PG", "Andhra Pradesh", "All",
          40.0, 250000, "Any", "₹10,000 for ITI, ₹15,000 for Polytechnic, ₹20,000 for Degree/Engg per year", "2026-12-31",
          ["Rice Card", "Mother & Student Aadhaar Card", "College Enrollment Proof", "Mother's Bank Account"],
          "Assistance for food and hostel expenses for students eligible for Jagananna Vidya Deevena.",
          "Processed simultaneously with RTF via JnanaBhumi portal.",
          "https://jnanabhumi.ap.gov.in", feat=1)

    add_s("Andhra Pradesh Videshi Vidya Deevena (Overseas Studies)",
          "Social Welfare Department, Government of Andhra Pradesh",
          "State Government", "Postgraduate", "Top 200 QS World Ranking Universities Abroad (PG / Ph.D.)", "Andhra Pradesh", "All",
          60.0, 800000, "Any", "Up to ₹1.25 Crore for Top 50 universities, up to ₹1 Crore for Top 100", "2026-06-30",
          ["Foreign University Offer Letter (Top 200 QS)", "GRE/GMAT/IELTS Score", "Income Certificate (< ₹8L)", "AP Domicile Certificate"],
          "Eligible students from SC, ST, BC, EBC and Minority categories pursuing PG abroad in world top-ranked institutions.",
          "Apply on JnanaBhumi overseas scholarship portal.",
          "https://jnanabhumi.ap.gov.in", status="Closed")

    add_s("Telangana ePASS Post-Matric Scholarship",
          "Backward Classes & SC/ST Welfare Departments, Government of Telangana",
          "State Government", "Undergraduate", "Intermediate, Diploma, Degree, Engineering, Pharmacy, MBA, MCA, PhD", "Telangana", "SC, ST, OBC, EWS",
          45.0, 200000, "Any", "Full tuition fee reimbursement + Maintenance Fee (Mess charges)", "2026-12-31",
          ["Telangana MeeSeva Income & Caste Certificate", "SSC Marks Card", "Intermediate/Degree Marks", "College Allotment Order", "Bank Passbook"],
          "Telangana students admitted to post-matric courses. Income ceiling: ₹2,00,000 for SC/ST and rural BC; ₹1,50,000 for urban BC.",
          "Apply online at telanganaepass.cgg.gov.in.",
          "https://telanganaepass.cgg.gov.in", feat=1)

    add_s("Telangana Mahatma Jyothiba Phule Overseas Vidya Nidhi",
          "Backward Classes Welfare Department, Government of Telangana",
          "State Government", "Postgraduate", "Master's Degree abroad in USA, UK, Australia, Canada, Germany", "Telangana", "OBC, EWS",
          60.0, 500000, "Any", "Up to ₹20,00,000 educational grant + one-way economy airfare", "2026-07-31",
          ["Foreign University I-20 / Offer Letter", "TOEFL/IELTS/GRE Score", "BC Caste Certificate", "Income Certificate (< ₹5L)"],
          "OBC and Economically Backward Class students from Telangana pursuing PG studies abroad.",
          "Apply on Telangana ePASS overseas portal.",
          "https://telanganaepass.cgg.gov.in", status="Closed")

    add_s("Telangana Chief Minister’s Overseas Scholarship Scheme for Minorities",
          "Minorities Welfare Department, Government of Telangana",
          "State Government", "Postgraduate", "Post Graduate courses in recognized foreign universities", "Telangana", "All",
          60.0, 500000, "Any", "Up to ₹20,00,000 grant for tuition and living expenses", "2026-07-31",
          ["Minority Certificate", "Foreign University Offer Letter", "Telangana Residence Proof", "Income Certificate"],
          "Religious minority students from Telangana admitted to postgraduate degree programs abroad.",
          "Apply through Telangana ePASS portal.",
          "https://telanganaepass.cgg.gov.in", is_min=1, status="Closed")

    add_s("Telangana Corporate College Admission & Scholarship Scheme",
          "Scheduled Castes Development Department, Telangana",
          "State Government", "PUC", "Intermediate (MPC / BiPC) in Top Corporate Junior Colleges", "Telangana", "SC, ST",
          70.0, 200000, "Any", "100% free corporate college education, residential accommodation and coaching for JEE/NEET", "2026-06-30",
          ["SSC / 10th Marks Card with GPA >= 7.0", "SC/ST Certificate", "MeeSeva Income Certificate"],
          "SC/ST students who excelled in Class 10 board examinations provided admission in premier residential junior colleges.",
          "Selection through counseling conducted by SC Development Department.",
          "https://telanganaepass.cgg.gov.in", status="Closed")

    add_s("Andhra Pradesh Ambedkar Overseas Vidya Nidhi for SC/ST",
          "Social Welfare Department, Government of Andhra Pradesh",
          "State Government", "Postgraduate", "Master's & Ph.D. abroad in USA, UK, Australia, New Zealand, Europe", "Andhra Pradesh", "SC, ST",
          60.0, 600000, "Any", "Up to ₹15,00,000 financial assistance for foreign studies", "2026-07-31",
          ["SC/ST Caste Certificate", "Foreign University Admission Proof", "Passport", "Income Certificate"],
          "SC and ST students domiciled in Andhra Pradesh pursuing higher education in top accredited foreign universities.",
          "Apply on JnanaBhumi portal.",
          "https://jnanabhumi.ap.gov.in", status="Closed")

    # --- West Bengal (6) ---
    add_s("Swami Vivekananda Merit-cum-Means Scholarship (SVMCM)",
          "Higher Education Department, Government of West Bengal",
          "State Government", "Undergraduate", "Higher Secondary, Degree, Engineering, Medical, Post-Graduate", "West Bengal", "All",
          60.0, 250000, "Any", "₹12,000 to ₹60,000 per annum depending on course (e.g. ₹60,000 for Medical/Engg)", "2026-12-31",
          ["West Bengal Domicile Certificate", "Madhyamik/HS Marksheet", "Income Certificate from BDO/SDO", "Admission Receipt", "Bank Passbook"],
          "Meritorious students domiciled in West Bengal with at least 60% marks in qualifying exam and family income under ₹2.50 Lakh.",
          "Apply on SVMCM portal (svmcm.wbhed.gov.in).",
          "https://svmcm.wbhed.gov.in", feat=1)

    add_s("West Bengal Kanyashree Prakalpa (K3 - Post Graduate Girls)",
          "Department of Women and Child Development, Govt. of West Bengal",
          "Girls Education", "Postgraduate", "Regular M.A, M.Sc, M.Com in recognized universities in WB", "West Bengal", "All",
          45.0, 99999999, "Female", "₹2,500/month for Science (₹30,000/yr), ₹2,000/month for Arts/Commerce (₹24,000/yr)", "2026-12-31",
          ["Kanyashree K2 ID / University Enrolment Letter", "Graduation Marksheet", "Aadhaar Card", "Bank Account Details"],
          "Unmarried female students pursuing regular postgraduate studies in West Bengal who have scored at least 45% in UG. No family income limit.",
          "Apply online through SVMCM portal choosing Kanyashree (K3) scheme.",
          "https://svmcm.wbhed.gov.in", is_girls=1, feat=1)

    add_s("West Bengal Oasis Post-Matric Scholarship for SC/ST/OBC",
          "Backward Classes Welfare Department, Government of West Bengal",
          "State Government", "Undergraduate", "Post-Matric, Higher Secondary, Diploma, Degree, PG", "West Bengal", "SC, ST, OBC",
          45.0, 250000, "Any", "Full tuition and examination fee reimbursement + maintenance allowance", "2026-12-15",
          ["Oasis Caste Certificate", "Income Certificate (< ₹2.5L for SC/ST, ₹1L for OBC)", "College Admission Receipt", "Aadhaar Card"],
          "SC, ST and OBC students residing in West Bengal studying in post-matric recognized institutions.",
          "Apply on Oasis portal (oasis.gov.in).",
          "https://oasis.gov.in")

    add_s("West Bengal Aikyashree Scholarship for Minority Students",
          "West Bengal Minorities Development and Finance Corporation (WBMDFC)",
          "State Government", "Undergraduate", "School, Higher Secondary, Graduation, Professional Courses", "West Bengal", "All",
          50.0, 250000, "Any", "Up to ₹33,000 per annum according to course level", "2026-12-15",
          ["Minority Declaration / Certificate", "West Bengal Domicile", "Income Certificate", "Marksheet", "Bank Passbook"],
          "Students belonging to Buddhist, Christian, Jain, Muslim, Parsee, or Sikh communities residing in West Bengal.",
          "Apply online at wbmdfcscholarship.in portal.",
          "https://wbmdfcscholarship.in", is_min=1)

    add_s("West Bengal Shikshashree Scheme for Day Scholars (Classes 5 to 8)",
          "Backward Classes Welfare Department, West Bengal",
          "School", "Class 5, Class 6, Class 7, Class 8", "West Bengal", "SC, ST",
          40.0, 250000, "Any", "₹800 per annum paid directly to bank account", "2026-11-30",
          ["SC/ST Certificate", "Banglar Shiksha Student ID", "Income Certificate", "Bank Details"],
          "Day scholar students belonging to SC and ST communities studying in Classes 5 to 8 in recognized schools in West Bengal.",
          "Applied through the Head of the School on Banglar Shiksha portal.",
          "https://banglarshiksha.gov.in")

    add_s("West Bengal Medhashree Scholarship for OBC Day Scholars",
          "Backward Classes Welfare Department, West Bengal",
          "School", "Class 5, Class 6, Class 7, Class 8", "West Bengal", "OBC",
          40.0, 250000, "Any", "₹800 per annum direct benefit transfer", "2026-11-30",
          ["OBC Certificate", "Banglar Shiksha ID", "Income Proof", "Bank Account"],
          "Pre-matric OBC students studying in Classes 5 to 8 in state government or recognized schools.",
          "Processed via school login on Oasis / Banglar Shiksha portal.",
          "https://oasis.gov.in")

    # --- Uttar Pradesh & Bihar (12) ---
    add_s("Uttar Pradesh Dashmottar Scholarship for Professional Courses",
          "Social Welfare & Backward Classes Welfare Dept, Government of UP",
          "State Government", "Undergraduate", "Degree, B.Tech, MBBS, B.Sc, B.Com, MBA, Polytechnic", "Uttar Pradesh", "All",
          50.0, 200000, "Any", "Non-refundable fees refund + up to ₹12,000 yearly maintenance stipend", "2026-12-20",
          ["UP Domicile Certificate", "Online Verified Income & Caste Certificate", "High School & Intermediate Marks", "College Fee Receipt"],
          "Students of General, OBC, SC, ST, Minority categories domiciled in UP studying in approved institutions. Income limit ₹2 Lakh (₹2.5L for SC/ST).",
          "Apply on scholarship.up.gov.in with verified DigiLocker documents.",
          "https://scholarship.up.gov.in", feat=1)

    add_s("UP Pre-Matric Scholarship for Classes 9 and 10",
          "Social Welfare Department, Government of Uttar Pradesh",
          "School", "Class 9, Class 10", "Uttar Pradesh", "All",
          45.0, 200000, "Any", "₹3,000 per annum direct bank transfer", "2026-11-20",
          ["UP Domicile", "Income Certificate (< ₹2L)", "Class 8 / 9 Marksheet", "Aadhaar Linked Account"],
          "Students enrolled in Class 9 or 10 in recognized schools in UP belonging to General, OBC, SC, ST, Minority categories.",
          "Apply on UP Scholarship portal.",
          "https://scholarship.up.gov.in")

    add_s("UP Post-Matric Inter Scholarship (Classes 11 and 12)",
          "Social Welfare Department, Uttar Pradesh",
          "PUC", "Class 11, Class 12", "Uttar Pradesh", "All",
          50.0, 200000, "Any", "₹3,500 to ₹5,000 per annum + fee waiver", "2026-11-30",
          ["High School / 10th Marksheet", "Online Verified Income Certificate", "School Fee Receipt"],
          "Students studying in Class 11 and 12 in UP Board, CBSE, or ICSE schools in Uttar Pradesh.",
          "Apply on scholarship.up.gov.in.",
          "https://scholarship.up.gov.in")

    add_s("UP Shramik Kalyan Balak/Balika Shiksha Protsahan Yojana",
          "UP Building and Other Construction Workers Welfare Board (BOCW)",
          "State Government", "School", "Class 1 to Graduation, Engineering, Medical, ITI", "Uttar Pradesh", "All",
          40.0, 150000, "Any", "₹1,000/month to ₹22,000/year depending on course level", "2026-12-15",
          ["Labour Card / BOCW Registration (Min 1 year old)", "Child School/College Bonafide", "Marksheet"],
          "Children of registered construction workers in Uttar Pradesh who are pursuing studies from primary school up to higher professional degrees.",
          "Apply at Labor Department office or online on upbocw.in.",
          "https://upbocw.in")

    add_s("UP Mukhyamantri Abhyudaya Free Coaching Scheme Stipend",
          "Social Welfare Department, Uttar Pradesh",
          "State Government", "Undergraduate", "UPSC, UPPSC, JEE, NEET, CDS, NDA Exam Aspirants", "Uttar Pradesh", "All",
          50.0, 99999999, "Any", "Free tablet / computer device + free comprehensive coaching by IAS/IPS officers", "2026-11-15",
          ["Graduation / 12th Marksheet", "UP Domicile Certificate", "Online Abhyudaya Test Scorecard"],
          "Talented youth belonging to economically weaker and rural backgrounds in UP preparing for competitive exams.",
          "Register on abhyuday.up.gov.in and appear for the online eligibility entrance test.",
          "https://abhyuday.up.gov.in")

    add_s("UP Post-Matric Scholarship for Other State Universities",
          "Social Welfare Department, Uttar Pradesh",
          "State Government", "Undergraduate", "Degree, PG, Engineering outside UP (Central/State Universities)", "Uttar Pradesh", "SC, ST, General",
          55.0, 250000, "Any", "Full non-refundable fee refund + central maintenance rate", "2026-12-20",
          ["UP Domicile Certificate", "Outside State University Bonafide", "Income Certificate (< ₹2.5L)", "DigiLocker Verification"],
          "UP domicile students studying in recognized government/central institutions outside Uttar Pradesh.",
          "Apply on UP Scholarship portal under 'Post-Matric Other State' section.",
          "https://scholarship.up.gov.in")

    add_s("Bihar Post-Matric Scholarship (PMS) for BC/EBC Students",
          "Backward Classes and Extremely Backward Classes Welfare Department, Bihar",
          "State Government", "Undergraduate", "Intermediate, ITI, Polytechnic, Degree, Engineering, Medical, PG", "Bihar", "OBC",
          45.0, 300000, "Any", "Up to ₹15,000 to ₹1,00,000 depending on course fee structure", "2026-12-20",
          ["Bihar Domicile Certificate", "BC/EBC Caste Certificate", "Income Certificate (< ₹3L)", "College Fee Receipt", "Bonafide Certificate"],
          "BC and EBC students domiciled in Bihar enrolled in post-matric courses in recognized colleges in Bihar or other states.",
          "Apply online at pmsonline.bih.nic.in portal.",
          "https://pmsonline.bih.nic.in", feat=1)

    add_s("Bihar Post-Matric Scholarship (PMS) for SC/ST Students",
          "Scheduled Castes and Scheduled Tribes Welfare Department, Bihar",
          "State Government", "Undergraduate", "Intermediate, ITI, Diploma, Degree, PG, Professional Degrees", "Bihar", "SC, ST",
          40.0, 300000, "Any", "Full college tuition fee reimbursement + monthly maintenance allowance", "2026-12-20",
          ["SC/ST Caste Certificate", "Bihar Residential Proof", "Income Certificate (< ₹3L)", "College Bonafide"],
          "Permanent residents of Bihar belonging to SC/ST categories pursuing higher studies in approved institutions.",
          "Apply on pmsonline.bih.nic.in.",
          "https://pmsonline.bih.nic.in", feat=1)

    add_s("Bihar Mukhyamantri Balak/Balika Protsahan Yojana (10th 1st Division)",
          "Education Department, Government of Bihar",
          "School", "Class 10 / Matric Passed with First Division", "Bihar", "All",
          60.0, 99999999, "Any", "₹10,000 one-time reward (₹8,000 for 2nd division SC/ST)", "2026-12-31",
          ["Matric Marksheet showing 1st Division", "Bihar Resident Certificate", "Aadhaar Linked Bank Passbook"],
          "Students who pass the Bihar School Examination Board (BSEB) Matric exam in the 1st division. All categories eligible.",
          "Apply online on Medhasoft portal (medhasoft.bih.nic.in).",
          "https://medhasoft.bih.nic.in", feat=1)

    add_s("Bihar Mukhyamantri Kanya Utthan Yojana (Graduation Scheme)",
          "Education Department, Government of Bihar",
          "Girls Education", "Undergraduate", "Any Bachelor's Degree (B.A, B.Sc, B.Com, Professional)", "Bihar", "All",
          40.0, 99999999, "Female", "₹50,000 one-time financial reward upon passing graduation", "2026-12-31",
          ["Graduation Final Year Marksheet/Degree", "Bihar Domicile Certificate", "Aadhaar Linked Bank Passbook"],
          "Female students who passed graduation from recognized universities in Bihar. No income ceiling. Direct incentive for women empowerment.",
          "Apply on MedhaSoft portal (medhasoft.bih.nic.in) under Kanya Utthan tab.",
          "https://medhasoft.bih.nic.in", is_girls=1, feat=1)

    add_s("Bihar Mukhyamantri Medhavriti Yojana for SC/ST Intermediate Girls",
          "Education Department, Bihar",
          "Girls Education", "PUC", "12th / Intermediate Passed (BSEB)", "Bihar", "SC, ST",
          60.0, 99999999, "Female", "₹15,000 for 1st Division; ₹10,000 for 2nd Division", "2026-12-31",
          ["Intermediate Marksheet", "SC/ST Certificate", "Residential Certificate", "Bank Details"],
          "SC and ST unmarried girls of Bihar passing Intermediate examination from Bihar Board.",
          "Apply on medhasoft.bih.nic.in.",
          "https://medhasoft.bih.nic.in", is_girls=1)

    add_s("Bihar Student Credit Card Scheme Interest Subsidy",
          "Bihar State Educational Finance Corporation",
          "State Government", "Undergraduate", "B.Tech, MBBS, B.Sc, B.Com, MBA, Polytechnic, Hotel Management", "Bihar", "All",
          50.0, 99999999, "Any", "Education loan up to ₹4,00,000 at 0% interest for girls/disabled, 1% for boys", "2026-12-31",
          ["10th & 12th Marksheets", "College Admission Letter", "Bihar Niwas Praman Patra", "Aadhaar Card"],
          "Bihar students who passed 12th standard admitted to approved degree or diploma courses requiring financial support for tuition and living.",
          "Apply on MNSSBY portal (7nishchay-yuvaupmission.bihar.gov.in).",
          "https://www.7nishchay-yuvaupmission.bihar.gov.in")

    # Continue adding remaining states, corporate, defence, sports & disability scholarships...
    print("Added State Scholarships. Proceeding to Corporate & Defence...")

generate_all_scholarships()
