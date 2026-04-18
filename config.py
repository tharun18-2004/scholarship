from pathlib import Path


DATA_FILE = Path("student_submissions.csv")
TRACKER_FILE = Path("tracked_scholarships.csv")
PROFILE_FILE = Path("saved_matcher_profiles.csv")
APPLICATION_FILE = Path("scholarship_applications.csv")

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

PORTAL_SCHOLARSHIPS = [
    {
        "scholarship_id": "NSP-UG-2026",
        "name": "National Merit Scholarship",
        "category": "Merit",
        "amount": 75000,
        "level": "Undergraduate",
        "income_limit": 250000,
        "marks_min": 85,
        "description": "Support for high-performing undergraduate students from eligible households.",
        "deadline": "2026-07-15",
        "official_url": "https://scholarships.gov.in/",
    },
    {
        "scholarship_id": "NSP-PG-2026",
        "name": "Postgraduate Academic Support Scheme",
        "category": "General",
        "amount": 90000,
        "level": "Postgraduate",
        "income_limit": 400000,
        "marks_min": 75,
        "description": "Financial assistance for postgraduate students pursuing professional and academic programs.",
        "deadline": "2026-08-10",
        "official_url": "https://scholarships.gov.in/",
    },
    {
        "scholarship_id": "SC-ST-TECH-2026",
        "name": "Technical Education Support Scholarship",
        "category": "SC/ST/OBC",
        "amount": 120000,
        "level": "Technical",
        "income_limit": 500000,
        "marks_min": 70,
        "description": "Support for students in engineering, computer science, and technical programs.",
        "deadline": "2026-06-30",
        "official_url": "https://scholarships.gov.in/",
    },
    {
        "scholarship_id": "MIN-NEED-2026",
        "name": "Income Support Education Grant",
        "category": "Need Based",
        "amount": 60000,
        "level": "Any",
        "income_limit": 200000,
        "marks_min": 60,
        "description": "Need-based grant for economically weaker students across approved courses.",
        "deadline": "2026-09-05",
        "official_url": "https://scholarships.gov.in/",
    },
    {
        "scholarship_id": "GOV-GIRLS-2026",
        "name": "Girls Higher Education Incentive",
        "category": "Women",
        "amount": 80000,
        "level": "Any",
        "income_limit": 500000,
        "marks_min": 65,
        "description": "Scholarship support for eligible girl students continuing higher education.",
        "deadline": "2026-07-28",
        "official_url": "https://scholarships.gov.in/",
    },
]

SSP_PORTAL_URL = "https://ssp.postmatric.karnataka.gov.in/homepage.aspx"

SSP_REQUIRED_FIELDS = [
    "Aadhaar Number",
    "Mobile Number",
    "Email ID",
    "SSLC Registration Number",
    "Caste And Income Certificate RD Number",
    "District / Taluk / Assembly / Address",
    "College Registration Number",
]

MONTH_PATTERN = (
    r"(January|February|March|April|May|June|July|August|September|October|November|December)"
    r"\s+\d{1,2}(?:,\s*\d{4})?"
)

REQUIREMENT_PATTERNS = {
    "Transcript": [r"\btranscript", r"\bacademic record", r"\bgrade sheet"],
    "Resume/CV": [r"\bresume\b", r"\bcv\b", r"\bcurriculum vitae"],
    "Statement Of Purpose": [r"\bstatement of purpose", r"\bpersonal statement", r"\bmotivation letter"],
    "Recommendation Letter": [r"\brecommendation letter", r"\breference letter", r"\bletter of recommendation"],
    "Financial Proof": [r"\bincome certificate", r"\bfinancial proof", r"\bneed-based", r"\bproof of income"],
    "Passport/ID": [r"\bpassport\b", r"\bidentity document", r"\bgovernment id"],
    "Language Test": [r"\bielts\b", r"\btoefl\b", r"\blanguage proficiency"],
}

OFFICIAL_SOURCES = {
    "All": {"domains": [], "label": "Mixed Sources", "priority": 0},
    "DAAD": {"domains": ["daad.de"], "label": "DAAD", "priority": 10},
    "Fulbright": {"domains": ["fulbrightonline.org"], "label": "Fulbright", "priority": 10},
    "Chevening": {"domains": ["chevening.org"], "label": "Chevening", "priority": 10},
    "Scholarships.com": {"domains": ["scholarships.com"], "label": "Scholarships.com", "priority": 6},
    "IEFA": {"domains": ["iefa.org"], "label": "IEFA", "priority": 6},
}

FIELD_PRESETS = {
    "Computer Science": "computer science software engineering data science artificial intelligence technology",
    "Engineering": "engineering mechanical electrical civil chemical industrial stem",
    "MBA / Business": "mba business management finance economics marketing entrepreneurship",
    "Medicine / Health": "medicine health biomedical nursing public health pharmacy dentistry",
    "Law": "law legal policy governance international law human rights",
    "Arts / Humanities": "arts humanities literature history philosophy design music film architecture",
    "Science": "science physics chemistry biology mathematics environmental science research",
    "Public Policy": "public policy governance development economics international relations leadership",
    "Education": "education teaching curriculum pedagogy learning development",
    "Custom": "",
}

COUNTRY_PRESETS = {
    "India": "india south asia international",
    "International": "international global",
    "USA": "usa united states north america",
    "UK": "uk united kingdom britain europe",
    "Canada": "canada north america",
    "Europe": "europe european union international",
    "Australia": "australia oceania international",
    "Asia": "asia international",
    "Africa": "africa international",
    "Custom": "",
}

STUDY_LEVEL_PRESETS = {
    "Undergraduate": "undergraduate bachelor bachelors college first-year",
    "Masters": "masters master postgraduate graduate taught masters",
    "PhD": "phd doctorate doctoral research doctorate",
    "Postdoc": "postdoc postdoctoral advanced research fellowship",
    "Research": "research fellowship project lab academic research",
    "Custom": "",
}

APPLICANT_TYPE_PRESETS = {
    "General": "student applicant",
    "Women": "women female woman gender diversity",
    "Minority / Underrepresented": "minority underrepresented inclusion diversity disadvantaged",
    "Need-Based": "need-based financial need low income tuition assistance",
    "Merit-Based": "merit academic excellence high achievement",
    "Athlete": "athlete sports athletic performance",
    "Researcher": "researcher research fellowship laboratory academic",
    "International Student": "international student study abroad global",
    "Custom": "",
}

SCHOLARSHIP_OPTIONS = {
    "General": ["Merit Scholarship", "Academic Excellence Grant"],
    "OBC": ["OBC Post Matric Scholarship", "State Education Support Scheme"],
    "SC": ["SC Post Matric Scholarship", "Top Class Education Scheme"],
    "ST": ["ST Post Matric Scholarship", "Tribal Student Support Scheme"],
    "EWS": ["EWS Tuition Assistance", "Income Based Merit Scholarship"],
    "Other": ["Institution Support Fund", "Private Merit Scholarship"],
}

FALLBACK_SCHOLARSHIPS = [
    {
        "title": "DAAD Scholarship Database",
        "url": "https://www.daad.de/en/studying-in-germany/scholarships/",
        "snippet": "Scholarship database for international students across multiple fields and study levels in Germany.",
        "source_name": "DAAD",
        "source_priority": 10,
        "keywords": ["international", "engineering", "computer science", "science", "research", "data science", "ai"],
        "countries": ["india", "international", "global"],
    },
    {
        "title": "Fulbright Foreign Student Program",
        "url": "https://foreign.fulbrightonline.org/",
        "snippet": "Graduate study and research opportunities for international students in the United States.",
        "source_name": "Fulbright",
        "source_priority": 10,
        "keywords": ["graduate", "research", "masters", "phd", "international", "business", "public policy", "arts"],
        "countries": ["india", "international", "global"],
    },
    {
        "title": "Chevening Scholarships",
        "url": "https://www.chevening.org/scholarships/",
        "snippet": "Fully funded UK government scholarships for future leaders pursuing one-year master's degrees.",
        "source_name": "Chevening",
        "source_priority": 10,
        "keywords": ["masters", "leadership", "public policy", "international"],
        "countries": ["india", "international", "global"],
    },
    {
        "title": "Commonwealth Scholarships",
        "url": "https://cscuk.fcdo.gov.uk/scholarships/",
        "snippet": "Scholarships for students from eligible Commonwealth countries for postgraduate study in the UK.",
        "source_name": "All",
        "source_priority": 8,
        "keywords": ["masters", "phd", "development", "public policy", "science", "engineering"],
        "countries": ["india", "pakistan", "bangladesh", "nigeria", "commonwealth", "international"],
    },
    {
        "title": "Erasmus Mundus Joint Masters Scholarships",
        "url": "https://www.eacea.ec.europa.eu/scholarships/erasmus-mundus-catalogue_en",
        "snippet": "European joint master's scholarships covering multiple disciplines for international students.",
        "source_name": "All",
        "source_priority": 8,
        "keywords": ["masters", "engineering", "computer science", "business", "data science", "international"],
        "countries": ["international", "global", "india"],
    },
    {
        "title": "Gates Cambridge Scholarship",
        "url": "https://www.gatescambridge.org/apply/",
        "snippet": "Full-cost scholarships for outstanding applicants pursuing postgraduate study at Cambridge.",
        "source_name": "All",
        "source_priority": 8,
        "keywords": ["phd", "masters", "research", "science", "engineering", "medicine", "law"],
        "countries": ["international", "global", "india"],
    },
    {
        "title": "Rhodes Scholarship",
        "url": "https://www.rhodeshouse.ox.ac.uk/scholarships/",
        "snippet": "Prestigious postgraduate scholarship for high-achieving students with leadership potential.",
        "source_name": "All",
        "source_priority": 8,
        "keywords": ["leadership", "masters", "phd", "law", "public policy", "arts", "science"],
        "countries": ["india", "international", "global"],
    },
    {
        "title": "Scholarships.com International Scholarships",
        "url": "https://www.scholarships.com/financial-aid/college-scholarships/scholarship-directory/residence-state/international",
        "snippet": "Searchable scholarship listings for international students across disciplines and income backgrounds.",
        "source_name": "Scholarships.com",
        "source_priority": 6,
        "keywords": ["undergraduate", "graduate", "international", "need-based", "merit"],
        "countries": ["international", "global"],
    },
    {
        "title": "IEFA International Scholarships",
        "url": "https://www.iefa.org/",
        "snippet": "International scholarship and grant listings for study abroad and degree programs.",
        "source_name": "IEFA",
        "source_priority": 6,
        "keywords": ["study abroad", "international", "undergraduate", "graduate"],
        "countries": ["international", "global"],
    },
    {
        "title": "AAUW International Fellowships",
        "url": "https://www.aauw.org/resources/programs/fellowships-grants/current-opportunities/international/",
        "snippet": "Funding for women pursuing full-time graduate or postgraduate study in the United States.",
        "source_name": "All",
        "source_priority": 7,
        "keywords": ["women", "graduate", "postgraduate", "research", "science", "arts"],
        "countries": ["international", "global", "india"],
    },
    {
        "title": "Inlaks Shivdasani Foundation Scholarships",
        "url": "https://www.inlaksfoundation.org/scholarships/",
        "snippet": "Scholarships for exceptional Indian students pursuing study abroad in selected subjects.",
        "source_name": "All",
        "source_priority": 7,
        "keywords": ["arts", "humanities", "social science", "architecture", "film", "music"],
        "countries": ["india"],
    },
    {
        "title": "Narotam Sekhsaria Scholarship Program",
        "url": "https://www.nsscholarship.net/",
        "snippet": "Interest-free scholarship loan for Indian students pursuing postgraduate studies abroad.",
        "source_name": "All",
        "source_priority": 7,
        "keywords": ["postgraduate", "masters", "mba", "engineering", "science", "management"],
        "countries": ["india"],
    },
    {
        "title": "JN Tata Endowment Loan Scholarship",
        "url": "https://jntataendowment.org/",
        "snippet": "Loan scholarships for Indian students going abroad for higher education.",
        "source_name": "All",
        "source_priority": 7,
        "keywords": ["higher education", "masters", "phd", "engineering", "business", "law", "medicine"],
        "countries": ["india"],
    },
    {
        "title": "Aga Khan Foundation International Scholarship Programme",
        "url": "https://the.akdn/en/what-we-do/developing-human-capacity/education/international-scholarship-programme",
        "snippet": "Postgraduate scholarship support for outstanding students from selected countries with financial need.",
        "source_name": "All",
        "source_priority": 8,
        "keywords": ["postgraduate", "financial need", "development", "medicine", "education", "science"],
        "countries": ["india", "pakistan", "bangladesh", "kenya", "uganda", "tanzania", "international"],
    },
    {
        "title": "ADB-Japan Scholarship Program",
        "url": "https://www.adb.org/work-with-us/careers/japan-scholarship-program",
        "snippet": "Scholarships for postgraduate studies in economics, management, science and technology, and development-related fields.",
        "source_name": "All",
        "source_priority": 8,
        "keywords": ["economics", "management", "science", "technology", "development", "public policy"],
        "countries": ["india", "asia", "international"],
    },
    {
        "title": "Mastercard Foundation Scholars Program",
        "url": "https://mastercardfdn.org/all/scholars/",
        "snippet": "Scholarships and leadership development for academically talented students facing economic barriers.",
        "source_name": "All",
        "source_priority": 8,
        "keywords": ["undergraduate", "graduate", "leadership", "economic barriers", "science", "business"],
        "countries": ["africa", "international", "global"],
    },
    {
        "title": "Women Techmakers Scholars Program",
        "url": "https://buildyourfuture.withgoogle.com/scholarships",
        "snippet": "Support for women in computer science and related technical fields.",
        "source_name": "All",
        "source_priority": 7,
        "keywords": ["computer science", "software", "technology", "women", "engineering", "ai"],
        "countries": ["international", "global", "india"],
    },
    {
        "title": "Google Generation Scholarship",
        "url": "https://buildyourfuture.withgoogle.com/scholarships",
        "snippet": "Scholarship support for students pursuing computer science and related technical careers.",
        "source_name": "All",
        "source_priority": 7,
        "keywords": ["computer science", "data science", "software", "technology", "engineering"],
        "countries": ["international", "global", "india"],
    },
    {
        "title": "Microsoft Tuition Scholarship",
        "url": "https://www.microsoft.com/en-us/diversity/programs/microsoftscholarship",
        "snippet": "Scholarship for students pursuing studies in computer science and STEM-related disciplines.",
        "source_name": "All",
        "source_priority": 7,
        "keywords": ["computer science", "engineering", "stem", "technology", "software"],
        "countries": ["international", "global"],
    },
    {
        "title": "Tata Scholarship for Cornell University",
        "url": "https://admissions.cornell.edu/cost-aid/tata-scholarship",
        "snippet": "Need-based financial aid for undergraduate students from India studying at Cornell.",
        "source_name": "All",
        "source_priority": 8,
        "keywords": ["undergraduate", "need-based", "engineering", "science", "business", "arts"],
        "countries": ["india"],
    },
    {
        "title": "Orange Tulip Scholarship",
        "url": "https://www.nesindia.org/scholarships/orange-tulip-scholarship",
        "snippet": "Scholarships for Indian students pursuing higher education in the Netherlands.",
        "source_name": "All",
        "source_priority": 7,
        "keywords": ["masters", "business", "engineering", "science", "design", "law"],
        "countries": ["india"],
    },
    {
        "title": "Singapore International Graduate Award",
        "url": "https://www.a-star.edu.sg/Scholarships/for-graduate-studies/singapore-international-graduate-award-singa",
        "snippet": "PhD scholarship for international students in biomedical sciences and physical sciences and engineering.",
        "source_name": "All",
        "source_priority": 8,
        "keywords": ["phd", "research", "biomedical", "engineering", "science", "computer science"],
        "countries": ["international", "global", "india"],
    },
    {
        "title": "Swiss Government Excellence Scholarships",
        "url": "https://www.sbfi.admin.ch/sbfi/en/home/education/scholarships-and-grants/swiss-government-excellence-scholarships.html",
        "snippet": "Research and arts scholarships for foreign scholars and artists in Switzerland.",
        "source_name": "All",
        "source_priority": 8,
        "keywords": ["research", "arts", "phd", "postdoctoral", "science", "humanities"],
        "countries": ["international", "global", "india"],
    },
]
