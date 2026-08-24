import os
from datetime import datetime, date, timedelta
from database import SessionLocal, init_db, Person, Company, Event, Relationship, Evidence, Thesis, Watchlist

def seed():
    init_db() # Create tables if they do not exist
    session = SessionLocal()
    
    # Clear existing data
    session.query(Watchlist).delete()
    session.query(Evidence).delete()
    session.query(Relationship).delete()
    session.query(Event).delete()
    session.query(Company).delete()
    session.query(Person).delete()
    session.query(Thesis).delete()
    session.commit()
    
    print("Database cleared. Seeding default data...")

    # Define some companies
    c1 = Company(
        id="comp_payflow",
        name="PayFlow India",
        website="https://payflow.in",
        sector="FinTech",
        sub_sector="Payments Infrastructure",
        geography="Bengaluru, India",
        funding_stage="SERIES_B",
        total_funding=24500000.0,
        known_investors=["Sequoia Capital India", "Matrix Partners", "Nexus Venture Partners"],
        employee_range="100-250",
        founding_year=2020
    )
    
    c2 = Company(
        id="comp_healthai",
        name="HealthAI Labs",
        website="https://healthailabs.io",
        sector="Healthcare",
        sub_sector="Clinical Automation",
        geography="Delhi NCR, India",
        funding_stage="SEED",
        total_funding=2100000.0,
        known_investors=["Kalaari Capital", "Lightspeed India"],
        employee_range="10-50",
        founding_year=2023
    )

    c3 = Company(
        id="comp_devflow",
        name="DevFlow Systems",
        website="https://devflow.io",
        sector="DevTools",
        sub_sector="CI/CD Infrastructure",
        geography="Bengaluru, India",
        funding_stage="STEALTH",
        total_funding=0.0,
        known_investors=[],
        employee_range="1-10",
        founding_year=2026
    )

    c_prev1 = Company(
        id="comp_tcs",
        name="Tata Consultancy Services",
        website="https://tcs.com",
        sector="IT Services",
        sub_sector="System Integration",
        geography="Mumbai, India",
        funding_stage="PUBLIC",
        total_funding=0.0,
        known_investors=[],
        employee_range="10000+",
        founding_year=1968
    )

    session.add_all([c1, c2, c3, c_prev1])
    session.commit()

    # Define people
    # 1. Arjun Mehta (Emerging Founder - Tier 2/3 transition)
    p1 = Person(
        id="p_arjun_mehta",
        full_name="Arjun Mehta",
        current_role="Founder & Builder",
        current_company="DevFlow Systems",
        location="Bengaluru",
        country="India",
        education=[
            {"degree": "B.Tech in Computer Science", "school": "IIT Bombay", "year": 2018}
        ],
        previous_companies=[
            {"company": "PayFlow India", "role": "Senior Product Manager", "years": "2020-2026"},
            {"company": "Tata Consultancy Services", "role": "Software Engineer", "years": "2018-2020"}
        ],
        skills=["Product Management", "FinTech APIs", "System Architecture", "React", "Python"],
        domains=["FinTech", "Developer Tools", "AI Infrastructure"],
        public_profiles={
            "github": "github.com/arjunmehta-dev",
            "personal": "arjunbuilds.dev",
            "linkedin": "linkedin.com/in/arjun-mehta-synthetic"
        },
        emergence_score=87,
        signal_velocity="UP_3",
        confidence="HIGH",
        first_seen=datetime.utcnow() - timedelta(days=180),
        last_updated=datetime.utcnow()
    )

    # 2. Priya Sharma (Pre-founder - Tier 3 Deep Domain Expert showing transition)
    p2 = Person(
        id="p_priya_sharma",
        full_name="Priya Sharma",
        current_role="Lead AI Research Scientist",
        current_company="HealthAI Labs",
        location="Delhi NCR",
        country="India",
        education=[
            {"degree": "Ph.D. in Machine Learning", "school": "IISc Bangalore", "year": 2021}
        ],
        previous_companies=[
            {"company": "IISc", "role": "Research Fellow", "years": "2018-2021"}
        ],
        skills=["PyTorch", "Medical Image Processing", "Generative AI", "NLP"],
        domains=["Healthcare", "Artificial Intelligence", "SaaS"],
        public_profiles={
            "github": "github.com/priyasharma-ml",
            "personal": "priyasharma.io",
            "linkedin": "linkedin.com/in/priya-sharma-synthetic"
        },
        emergence_score=76,
        signal_velocity="UP_2",
        confidence="MEDIUM",
        first_seen=datetime.utcnow() - timedelta(days=120),
        last_updated=datetime.utcnow()
    )

    # 3. Sanjay Iyer (False Positive - Corporate Intrapreneur, stays at company)
    p3 = Person(
        id="p_sanjay_iyer",
        full_name="Sanjay Iyer",
        current_role="Distinguished Engineer",
        current_company="PayFlow India",
        location="Bengaluru",
        country="India",
        education=[
            {"degree": "M.S. in Software Systems", "school": "BITS Pilani", "year": 2012}
        ],
        previous_companies=[
            {"company": "TCS", "role": "Tech Lead", "years": "2012-2016"}
        ],
        skills=["Distributed Systems", "Go", "Docker", "Kubernetes"],
        domains=["FinTech", "Cloud Engineering"],
        public_profiles={
            "github": "github.com/sanjaysystems",
            "linkedin": "linkedin.com/in/sanjay-iyer-synthetic"
        },
        emergence_score=38,
        signal_velocity="STABLE",
        confidence="HIGH",
        first_seen=datetime.utcnow() - timedelta(days=365),
        last_updated=datetime.utcnow()
    )

    # 4. Meera Sen (False Positive - Academic/Researcher, stays in academia)
    p4 = Person(
        id="p_meera_sen",
        full_name="Dr. Meera Sen",
        current_role="Assistant Professor",
        current_company="IISc Bangalore",
        location="Bengaluru",
        country="India",
        education=[
            {"degree": "Ph.D. in Computer Science", "school": "Stanford University", "year": 2019}
        ],
        previous_companies=[],
        skills=["Algorithmic game theory", "Reinforcement learning"],
        domains=["Artificial Intelligence", "Academic Research"],
        public_profiles={
            "personal": "iiscdep.in/meerasen",
            "linkedin": "linkedin.com/in/meera-sen-synthetic"
        },
        emergence_score=24,
        signal_velocity="STABLE",
        confidence="HIGH",
        first_seen=datetime.utcnow() - timedelta(days=300),
        last_updated=datetime.utcnow()
    )

    # 5. Vikram Malhotra (Repeat Founder - Tier 1 obvious founder launching next company)
    p5 = Person(
        id="p_vikram_malhotra",
        full_name="Vikram Malhotra",
        current_role="Entrepreneur in Residence",
        current_company="Example Ventures",
        location="Mumbai",
        country="India",
        education=[
            {"degree": "B.Com", "school": "HR College Mumbai", "year": 2015}
        ],
        previous_companies=[
            {"company": "KredCard (Acquired)", "role": "Co-founder & CEO", "years": "2018-2024"}
        ],
        skills=["Team Building", "Venture Capital", "Growth Marketing", "FinTech"],
        domains=["FinTech", "SaaS"],
        public_profiles={
            "personal": "vikramm.xyz",
            "linkedin": "linkedin.com/in/vikram-malhotra-synthetic"
        },
        emergence_score=92,
        signal_velocity="UP_3",
        confidence="HIGH",
        first_seen=datetime.utcnow() - timedelta(days=90),
        last_updated=datetime.utcnow()
    )

    session.add_all([p1, p2, p3, p4, p5])
    session.commit()

    # Timeline Events
    # Arjun Mehta Events (High Convergence & Velocity)
    e1 = Event(
        id="ev_arjun_1",
        person_id="p_arjun_mehta",
        company_id="comp_payflow",
        event_type="JOINED_COMPANY",
        event_date=date(2020, 6, 15),
        detection_date=date(2020, 6, 20),
        description="Joined PayFlow India as Senior Product Manager, driving payments API suite.",
        confidence="HIGH"
    )
    
    e2 = Event(
        id="ev_arjun_2",
        person_id="p_arjun_mehta",
        event_type="LAUNCHED_PROJECT",
        event_date=date(2026, 1, 10),
        detection_date=date(2026, 1, 12),
        description="Launched open-source developer project 'DevFlow-CLI', a pipeline orchestrator for local testing.",
        confidence="HIGH",
        evidence_excerpt="Published initial commit of DevFlow-CLI. Description: local CI/CD pipelines in YAML."
    )

    e3 = Event(
        id="ev_arjun_3",
        person_id="p_arjun_mehta",
        company_id="comp_payflow",
        event_type="LEFT_COMPANY",
        event_date=date(2026, 3, 1),
        detection_date=date(2026, 3, 5),
        description="Left full-time role as Senior PM at PayFlow India after 5.7 years.",
        confidence="HIGH"
    )

    e4 = Event(
        id="ev_arjun_4",
        person_id="p_arjun_mehta",
        event_type="LAUNCHED_WEBSITE",
        event_date=date(2026, 4, 15),
        detection_date=date(2026, 4, 16),
        description="Registered domain 'arjunbuilds.dev' and launched a portfolio showcasing developer workflows.",
        confidence="HIGH"
    )

    e5 = Event(
        id="ev_arjun_5",
        person_id="p_arjun_mehta",
        event_type="OPEN_SOURCE_ACTIVITY",
        event_date=date(2026, 5, 20),
        detection_date=date(2026, 5, 22),
        description="GitHub repository 'DevFlow-CLI' passed 1,000 stars and is active with 12 contributors.",
        confidence="HIGH",
        evidence_excerpt="Gained 1,400 Github stars in 4 months. Active PR review cadence."
    )

    e6 = Event(
        id="ev_arjun_6",
        person_id="p_arjun_mehta",
        event_type="STARTED_HIRING",
        event_date=date(2026, 6, 12),
        detection_date=date(2026, 6, 15),
        description="Posted developer roles on Github discussions and X seeking collaborators for DevFlow-CLI cloud engine.",
        confidence="MEDIUM",
        evidence_excerpt="Looking for a founding backend engineer to build out DevFlow cloud infrastructure. Remote/Bengaluru."
    )

    e7 = Event(
        id="ev_arjun_7",
        person_id="p_arjun_mehta",
        company_id="comp_devflow",
        event_type="REGISTERED_COMPANY",
        event_date=date(2026, 7, 2),
        detection_date=date(2026, 7, 10),
        description="Registered 'DevFlow Systems Private Limited' in Bengaluru, listing Arjun Mehta as Director.",
        confidence="HIGH",
        evidence_excerpt="MCA India corporate filings record: Registration of DevFlow Systems Private Limited on July 2, 2026."
    )

    # Priya Sharma Events (Pre-founder - domain expert transition)
    e8 = Event(
        id="ev_priya_1",
        person_id="p_priya_sharma",
        company_id="comp_healthai",
        event_type="JOINED_COMPANY",
        event_date=date(2021, 9, 1),
        detection_date=date(2021, 9, 5),
        description="Joined HealthAI Labs as Lead AI Research Scientist after Ph.D.",
        confidence="HIGH"
    )

    e9 = Event(
        id="ev_priya_2",
        person_id="p_priya_sharma",
        event_type="PUBLISHED_RESEARCH",
        event_date=date(2025, 11, 10),
        detection_date=date(2025, 11, 15),
        description="Published research paper 'Agentic Diagnostics: Streamlining Clinical Workflows with Small Language Models' in NeurIPS.",
        confidence="HIGH",
        evidence_excerpt="NeurIPS 2025: Sharma et al., Clinical Pipeline Orchestration using LLM Agents."
    )

    e10 = Event(
        id="ev_priya_3",
        person_id="p_priya_sharma",
        company_id="comp_healthai",
        event_type="LEFT_COMPANY",
        event_date=date(2026, 5, 1),
        detection_date=date(2026, 5, 4),
        description="Resigned from Lead Scientist position at HealthAI Labs.",
        confidence="HIGH"
    )

    e11 = Event(
        id="ev_priya_4",
        person_id="p_priya_sharma",
        event_type="LAUNCHED_PROJECT",
        event_date=date(2026, 6, 18),
        detection_date=date(2026, 6, 20),
        description="Launched open-source prototype 'ClinixFlow', a parser that converts EHR transcripts into structured API calls.",
        confidence="HIGH"
    )

    # Vikram Malhotra Events (Repeat Founder)
    e12 = Event(
        id="ev_vikram_1",
        person_id="p_vikram_malhotra",
        event_type="LEFT_COMPANY",
        event_date=date(2024, 8, 1),
        detection_date=date(2024, 8, 5),
        description="Exited KredCard following its acquisition by a leading commercial bank.",
        confidence="HIGH"
    )

    e13 = Event(
        id="ev_vikram_2",
        person_id="p_vikram_malhotra",
        event_type="REGISTERED_COMPANY",
        event_date=date(2026, 7, 20),
        detection_date=date(2026, 7, 25),
        description="Registered 'Newco FinTech Ventures' in MCA Mumbai filings.",
        confidence="HIGH"
    )

    # Sanjay Iyer Events (False Positive - Active within current company)
    e14 = Event(
        id="ev_sanjay_1",
        person_id="p_sanjay_iyer",
        company_id="comp_payflow",
        event_type="PROMOTED",
        event_date=date(2024, 3, 1),
        detection_date=date(2024, 3, 5),
        description="Promoted to Distinguished Engineer at PayFlow India.",
        confidence="HIGH"
    )

    e15 = Event(
        id="ev_sanjay_2",
        person_id="p_sanjay_iyer",
        event_type="LAUNCHED_PROJECT",
        event_date=date(2026, 2, 10),
        detection_date=date(2026, 2, 12),
        description="Published a public developer utility 'Go-Queue-Admin' to debug Kafka instances.",
        confidence="HIGH"
    )

    session.add_all([e1, e2, e3, e4, e5, e6, e7, e8, e9, e10, e11, e12, e13, e14, e15])
    session.commit()

    # Evidences
    ev1 = Evidence(
        id="evid_1",
        event_id="ev_arjun_7",
        source_url="https://mca.gov.in/filings/company/U72900KA2026PTC192834",
        source_title="Ministry of Corporate Affairs Company Registry Database",
        source_type="TIER_1",
        date_accessed=date(2026, 7, 10),
        excerpt="Incorporated: DevFlow Systems Private Limited. Authorized Capital: INR 10,00,000. Directors: Arjun Mehta, Rohan Das."
    )
    
    ev2 = Evidence(
        id="evid_2",
        event_id="ev_arjun_5",
        source_url="https://github.com/arjunmehta-dev/devflow-cli",
        source_title="GitHub Repository: arjunmehta-dev/devflow-cli",
        source_type="TIER_1",
        date_accessed=date(2026, 5, 22),
        excerpt="Total Stars: 1,432. Total Forks: 112. Languages: Go 85%, Shell 15%. Commits by Arjun Mehta: 248."
    )

    ev3 = Evidence(
        id="evid_3",
        event_id="ev_arjun_3",
        source_url="https://linkedin.com/in/arjun-mehta-synthetic/posts",
        source_title="LinkedIn Post: Arjun Mehta update",
        source_type="TIER_3",
        date_accessed=date(2026, 3, 5),
        excerpt="After an incredible 5+ years at PayFlow helping build the UPI router, I'm signing off today. Time to build something new from scratch."
    )

    ev4 = Evidence(
        id="evid_4",
        event_id="ev_priya_2",
        source_url="https://neurips.cc/virtual/2025/paper/9283",
        source_title="NeurIPS 2025 Publications Index",
        source_type="TIER_1",
        date_accessed=date(2025, 11, 15),
        excerpt="Paper: Agentic Diagnostics: Streamlining Clinical Workflows with Small Language Models. Authors: Priya Sharma, Arvind Sen."
    )

    session.add_all([ev1, ev2, ev3, ev4])
    session.commit()

    # Seed Relationships
    r1 = Relationship(
        id="rel_1",
        person_1_id="p_arjun_mehta",
        person_2_id="p_sanjay_iyer",
        company_id="comp_payflow",
        relationship_type="WORKED_WITH",
        strength=85,
        recency=date(2026, 2, 28),
        evidence="Worked together at PayFlow India for 5 years on core engineering projects."
    )

    r2 = Relationship(
        id="rel_2",
        person_1_id="p_arjun_mehta",
        person_2_id="p_vikram_malhotra",
        relationship_type="ADVISED",
        strength=45,
        recency=date(2026, 5, 10),
        evidence="Vikram Malhotra listed as advisor in DevFlow github contributors discuss board."
    )

    session.add_all([r1, r2])
    session.commit()

    # Seed Watchlist
    w1 = Watchlist(
        id="w_arjun",
        person_id="p_arjun_mehta",
        added_at=datetime.utcnow() - timedelta(days=15),
        last_reviewed_at=datetime.utcnow() - timedelta(days=15),
        last_seen_score=72
    )
    session.add(w1)
    session.commit()

    # Seed Default Thesis
    t1 = Thesis(
        id="thesis_general",
        name="Fintech & SaaS Sourcing Thesis",
        sectors=["FinTech", "SaaS", "Developer Tools", "AI Infrastructure"],
        stages=["STEALTH", "PRE_SEED", "SEED"],
        locations=["Bengaluru", "Delhi NCR", "Mumbai"],
        archetypes=["Operator → Founder", "Technical Builder", "Repeat Founder"],
        cheque_range="$1M-$5M"
    )
    session.add(t1)
    session.commit()

    # Seed Historical Backtest Cohort (T represents target funding date)
    # Target funding announced date for cohort: August 2026.
    cohort_people = [
        # Candidate 1: Kunal Verma (Successfully detected 6 and 3 months before)
        Person(
            id="hist_kunal_verma",
            full_name="Kunal Verma",
            current_role="Founder",
            current_company="Apex AI",
            location="Bengaluru",
            country="India",
            education=[{"degree": "IIT Kharagpur", "school": "B.Tech", "year": 2017}],
            previous_companies=[{"company": "Razorpay", "role": "VP of Engineering", "years": "2019-2025"}],
            skills=["AI Infrastructure", "Orchestration", "API design", "Go", "Python"],
            domains=["Artificial Intelligence", "FinTech", "Developer Tools"],
            public_profiles={"github": "github.com/kunalv", "linkedin": "linkedin.com/in/kunal-v-mock"},
            emergence_score=94,
            signal_velocity="STABLE",
            confidence="HIGH",
            first_seen=datetime(2025, 6, 1)
        ),
        # Candidate 2: Nisha Patel (Detected 3 months before)
        Person(
            id="hist_nisha_patel",
            full_name="Nisha Patel",
            current_role="Founder & CEO",
            current_company="KlinicFlow",
            location="Delhi NCR",
            country="India",
            education=[{"degree": "AIIMS Delhi", "school": "MD", "year": 2016}],
            previous_companies=[{"company": "Apollo Hospitals", "role": "Clinical Director", "years": "2018-2025"}],
            skills=["Healthcare Operations", "Clinical Auditing", "Python", "SaaS"],
            domains=["Healthcare", "SaaS", "Developer Tools"],
            public_profiles={"linkedin": "linkedin.com/in/nisha-p-mock"},
            emergence_score=81,
            signal_velocity="STABLE",
            confidence="HIGH",
            first_seen=datetime(2025, 9, 1)
        ),
        # Candidate 3: Rohan Saxena (False Positive in backtesting - started agency/consultancy instead of funded startup)
        Person(
            id="hist_rohan_saxena",
            full_name="Rohan Saxena",
            current_role="Principal Consultant",
            current_company="Saxena Consulting",
            location="Mumbai",
            country="India",
            education=[{"degree": "IIM Ahmedabad", "school": "MBA", "year": 2015}],
            previous_companies=[{"company": "McKinsey & Co", "role": "Associate Partner", "years": "2015-2025"}],
            skills=["Strategy", "Business Development"],
            domains=["Consulting", "FinTech"],
            public_profiles={"linkedin": "linkedin.com/in/rohan-s-mock"},
            emergence_score=68,
            signal_velocity="STABLE",
            confidence="MEDIUM",
            first_seen=datetime(2025, 12, 1)
        )
    ]
    session.add_all(cohort_people)
    session.commit()

    # Timings for Kunal Verma (Funding Date: August 1, 2026)
    # T-12m: Aug 1, 2025. T-6m: Feb 1, 2026. T-3m: May 1, 2026.
    cohort_events = [
        # Kunal events
        Event(
            id="ev_kunal_1", person_id="hist_kunal_verma", event_type="LEFT_COMPANY",
            event_date=date(2025, 8, 15), detection_date=date(2025, 8, 20),
            description="Left VP Engineering role at Razorpay.", confidence="HIGH"
        ),
        Event(
            id="ev_kunal_2", person_id="hist_kunal_verma", event_type="LAUNCHED_PROJECT",
            event_date=date(2025, 10, 10), detection_date=date(2025, 10, 15),
            description="Created open-source neural router 'ApexRouter' in Go.", confidence="HIGH"
        ),
        Event(
            id="ev_kunal_5", person_id="hist_kunal_verma", event_type="LAUNCHED_WEBSITE",
            event_date=date(2025, 11, 5), detection_date=date(2025, 11, 10),
            description="Registered domain apexai.io and set up product preview page.", confidence="HIGH"
        ),
        Event(
            id="ev_kunal_3", person_id="hist_kunal_verma", event_type="REGISTERED_COMPANY",
            event_date=date(2026, 1, 20), detection_date=date(2026, 1, 25),
            description="Registered corporate entity 'Apex AI Systems Private Limited' in MCA Bangalore.", confidence="HIGH"
        ),
        Event(
            id="ev_kunal_6", person_id="hist_kunal_verma", event_type="OPEN_SOURCE_ACTIVITY",
            event_date=date(2026, 4, 10), detection_date=date(2026, 4, 12),
            description="ApexRouter repository passed 2,500 Github stars and added 8 contributors.", confidence="HIGH"
        ),
        Event(
            id="ev_kunal_4", person_id="hist_kunal_verma", event_type="ANNOUNCED_FUNDRAISING",
            event_date=date(2026, 4, 25), detection_date=date(2026, 4, 28),
            description="Began hiring founding engineers, signaling active seed raise.", confidence="MEDIUM"
        ),
        Event(
            id="ev_kunal_funding", person_id="hist_kunal_verma", event_type="RAISED_FUNDING",
            event_date=date(2026, 8, 1), detection_date=date(2026, 8, 2),
            description="Announced Seed round of $4,500,000 led by Peak XV Partners.", confidence="HIGH"
        ),

        # Nisha Patel events (Funding Date: August 15, 2026)
        # T-6m: Feb 15, 2026. T-3m: May 15, 2026.
        Event(
            id="ev_nisha_1", person_id="hist_nisha_patel", event_type="LEFT_COMPANY",
            event_date=date(2026, 1, 10), detection_date=date(2026, 1, 15),
            description="Left Apollo Hospitals clinical lead position.", confidence="HIGH"
        ),
        Event(
            id="ev_nisha_2", person_id="hist_nisha_patel", event_type="LAUNCHED_WEBSITE",
            event_date=date(2026, 2, 15), detection_date=date(2026, 2, 20),
            description="Registered domain 'klinicflow.co' and launched landing page.", confidence="HIGH"
        ),
        Event(
            id="ev_nisha_3", person_id="hist_nisha_patel", event_type="REGISTERED_COMPANY",
            event_date=date(2026, 4, 10), detection_date=date(2026, 4, 15),
            description="Registered corporate entity 'KlinicFlow Health Technologies Pvt Ltd'.", confidence="HIGH"
        ),
        Event(
            id="ev_nisha_4", person_id="hist_nisha_patel", event_type="LAUNCHED_PROJECT",
            event_date=date(2026, 4, 20), detection_date=date(2026, 4, 25),
            description="Launched clinix-helper open source parsing script.", confidence="HIGH"
        ),
        Event(
            id="ev_nisha_funding", person_id="hist_nisha_patel", event_type="RAISED_FUNDING",
            event_date=date(2026, 8, 15), detection_date=date(2026, 8, 16),
            description="Announced Pre-Seed funding of $800,000 led by India Quotient.", confidence="HIGH"
        ),

        # Rohan Saxena events (No funding - False Positive check)
        Event(
            id="ev_saxena_1", person_id="hist_rohan_saxena", event_type="LEFT_COMPANY",
            event_date=date(2025, 11, 1), detection_date=date(2025, 11, 5),
            description="Left McKinsey & Company.", confidence="HIGH"
        ),
        Event(
            id="ev_saxena_2", person_id="hist_rohan_saxena", event_type="LAUNCHED_WEBSITE",
            event_date=date(2026, 1, 10), detection_date=date(2026, 1, 15),
            description="Launched personal website marketing management consulting services.", confidence="HIGH"
        )
    ]
    session.add_all(cohort_events)
    session.commit()

    # Add relationships for cohort to provide Network Signal (+5)
    rel_kunal = Relationship(
        id="rel_kunal_1", person_1_id="hist_kunal_verma", person_2_id="p_sanjay_iyer",
        relationship_type="WORKED_WITH", strength=80, recency=date(2025, 5, 1),
        evidence="Prior colleagues at Razorpay."
    )
    
    rel_nisha = Relationship(
        id="rel_nisha_1", person_1_id="hist_nisha_patel", person_2_id="p_priya_sharma",
        relationship_type="WORKED_WITH", strength=75, recency=date(2025, 10, 1),
        evidence="Collaborators on NeurIPS healthcare ML paper."
    )
    session.add_all([rel_kunal, rel_nisha])
    session.commit()

    # Add evidence to boost validation metrics
    ev_kunal_1 = Evidence(
        id="ev_hist_k_1", event_id="ev_kunal_3",
        source_url="https://mca.gov.in/company/apex-ai",
        source_title="MCA Company Registry Database", source_type="TIER_1",
        date_accessed=date(2026, 1, 26), excerpt="Apex AI Systems incorporated by Kunal Verma."
    )
    ev_kunal_2 = Evidence(
        id="ev_hist_k_2", event_id="ev_kunal_2",
        source_url="https://github.com/kunalv/apexrouter",
        source_title="Github Repository kunalv/apexrouter", source_type="TIER_1",
        date_accessed=date(2025, 10, 15), excerpt="ApexRouter Go CLI stars: 1,840."
    )
    
    ev_nisha_1 = Evidence(
        id="ev_hist_n_1", event_id="ev_nisha_3",
        source_url="https://mca.gov.in/company/klinicflow",
        source_title="MCA Company Registry Database", source_type="TIER_1",
        date_accessed=date(2026, 4, 15), excerpt="KlinicFlow Health Technologies incorporated."
    )
    ev_nisha_2 = Evidence(
        id="ev_hist_n_2", event_id="ev_nisha_4",
        source_url="https://github.com/nishap/clinix-helper",
        source_title="Github Repository nishap/clinix-helper", source_type="TIER_1",
        date_accessed=date(2026, 4, 26), excerpt="Initial code release of EHR parsing helper."
    )
    
    session.add_all([ev_kunal_1, ev_kunal_2, ev_nisha_1, ev_nisha_2])
    session.commit()
    
    session.close()
    print("Database seeding completed.")

if __name__ == "__main__":
    seed()
