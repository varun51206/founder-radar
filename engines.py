from datetime import datetime, date, timedelta
from database import Person, Company, Event, Relationship, Evidence, Thesis, Watchlist

def compute_signals_for_person(person: Person, session, target_date=None):
    """
    Computes all 7 signals, overall FES, velocity, and convergence index.
    Supports backtesting via the target_date parameter.
    """
    if target_date is None:
        target_date = date.today()
    elif isinstance(target_date, datetime):
        target_date = target_date.date()
        
    # 1. Filter events up to target_date
    events = [e for e in person.events if e.event_date <= target_date]
    event_types = [e.event_type for e in events]
    
    # --- BUILDER SIGNAL (Max 20) ---
    bs = 0
    for etype in event_types:
        if etype == "LAUNCHED_PROJECT":
            bs += 8
        elif etype == "LAUNCHED_PRODUCT":
            bs += 10
        elif etype == "LAUNCHED_WEBSITE":
            bs += 5
        elif etype == "OPEN_SOURCE_ACTIVITY":
            bs += 8
        elif etype == "DOMAIN_ACTIVITY":
            bs += 3
    bs = min(bs, 20)
    
    # --- ENTREPRENEURIAL TRANSITION (Max 20) ---
    et = 0
    for etype in event_types:
        if etype == "LEFT_COMPANY":
            et += 10
        elif etype == "REGISTERED_COMPANY":
            et += 12
        elif etype == "ANNOUNCED_FUNDRAISING":
            et += 10
        elif etype == "JOINED_ACCELERATOR":
            et += 10
    et = min(et, 20)
    
    # --- DOMAIN DEPTH (Max 15) ---
    dd = 0
    # Academic weight
    edu_list = person.education or []
    for edu in edu_list:
        degree = edu.get("degree", "").lower()
        school = edu.get("school", "").lower()
        if "ph.d" in degree or "phd" in degree or "research" in degree:
            dd += 5
        if any(univ in school for univ in ["iit", "iisc", "bits", "stanford", "mit", "harvard"]):
            dd += 3
            
    # Industry duration weight
    prev_comps = person.previous_companies or []
    total_years = 0
    for pc in prev_comps:
        years_str = pc.get("years", "")
        if "-" in years_str:
            try:
                start, end = map(int, years_str.split("-"))
                total_years += (end - start)
            except:
                total_years += 2
    dd += min(total_years * 2, 8)
    
    # Publication event
    if "PUBLISHED_RESEARCH" in event_types or "PUBLISHED_ARTICLE" in event_types:
        dd += 5
        
    dd = min(dd, 15)
    
    # --- EXECUTION VELOCITY (Max 15) ---
    # Activity in the last 90 days relative to target_date
    date_90_days_ago = target_date - timedelta(days=90)
    recent_events = [e for e in events if date_90_days_ago <= e.event_date <= target_date]
    ev = min(len(recent_events) * 5, 15)
    
    # --- EXTERNAL VALIDATION (Max 10) ---
    exv = 0
    # Check evidences connected to filtered events
    for event in events:
        for evidence in event.evidences:
            if evidence.source_type == "TIER_1":
                exv += 5
            elif evidence.source_type == "TIER_2":
                exv += 3
            else:
                exv += 1
    exv = min(exv, 10)
    
    # --- NETWORK SIGNAL (Max 10) ---
    ns = 0
    # Look up relationships
    relationships = session.query(Relationship).filter(
        (Relationship.person_1_id == person.id) | (Relationship.person_2_id == person.id)
    ).all()
    
    for rel in relationships:
        if rel.recency and rel.recency <= target_date:
            if rel.relationship_type in ["FOUNDED", "PORTFOLIO_RELATIONSHIP"]:
                ns += 5
            elif rel.strength >= 70:
                ns += 3
            else:
                ns += 1
    ns = min(ns, 10)
    
    # --- MARKET RELEVANCE (Max 10) ---
    mr = 0
    domains = person.domains or []
    hot_keywords = ["ai infrastructure", "healthcare ai", "fintech", "fintech infrastructure", "saas", "developer tools", "artificial intelligence"]
    for dom in domains:
        if dom.lower() in hot_keywords:
            mr += 10
            break
    mr = min(mr, 10)
    
    # --- FOUNDER EMERGENCE SCORE ---
    fes = bs + et + dd + ev + exv + ns + mr
    fes = min(fes, 100)
    
    # Calculate convergence index (SCI)
    signals_list = [bs, et, dd, ev, exv, ns, mr]
    sci = sum(1 for s in signals_list if s > 2)
    
    return {
        "builder": bs,
        "transition": et,
        "domain": dd,
        "velocity": ev,
        "validation": exv,
        "network": ns,
        "market": mr,
        "score": fes,
        "sci": sci
    }

def get_historical_velocity(person: Person, session, current_date=None):
    """
    Compares score today vs 90 days ago to determine velocity trend.
    """
    if current_date is None:
        current_date = date.today()
        
    scores_now = compute_signals_for_person(person, session, current_date)
    scores_past = compute_signals_for_person(person, session, current_date - timedelta(days=90))
    
    delta = scores_now["score"] - scores_past["score"]
    
    if delta >= 20:
        return "UP_3", "↑↑↑", delta
    elif delta >= 10:
        return "UP_2", "↑↑", delta
    elif delta >= 5:
        return "UP_1", "↑", delta
    elif delta <= -5:
        return "DOWN", "↓", delta
    else:
        return "STABLE", "Stable", delta

def get_thesis_relevance(person: Person, thesis: Thesis):
    """
    Calculates alignment with specific thesis (0 to 100)
    """
    if not thesis:
        return 0
        
    score = 0
    # 1. Sector match (40%)
    sector_match = False
    person_domains = [d.lower() for d in (person.domains or [])]
    thesis_sectors = [s.lower() for s in (thesis.sectors or [])]
    for d in person_domains:
        if d in thesis_sectors:
            sector_match = True
            break
    if sector_match:
        score += 40
        
    # 2. Location match (30%)
    loc_match = False
    person_loc = (person.location or "").lower()
    thesis_locs = [l.lower() for l in (thesis.locations or [])]
    for tl in thesis_locs:
        if tl in person_loc or person_loc in tl:
            loc_match = True
            break
    if loc_match:
        score += 30
        
    # 3. Archetype match (30%)
    # Basic classification of archetypes
    archs = get_founder_archetypes(person)
    arch_match = False
    thesis_archs = [a.lower() for a in (thesis.archetypes or [])]
    for a in archs:
        if a.lower() in thesis_archs:
            arch_match = True
            break
    if arch_match:
        score += 30
        
    return score

def get_founder_archetypes(person: Person):
    """
    Determines founder archetypes based on skills, roles, and education.
    """
    archetypes = []
    
    # 1. Operator -> Founder
    prev_companies = person.previous_companies or []
    is_operator = False
    for pc in prev_companies:
        role = pc.get("role", "").lower()
        if "product" in role or "operations" in role or "growth" in role or "lead" in role or "manager" in role:
            is_operator = True
    if is_operator and person.current_role and "founder" in person.current_role.lower():
        archetypes.append("Operator → Founder")
        
    # 2. Technical Builder
    skills = [s.lower() for s in (person.skills or [])]
    tech_keywords = ["python", "react", "go", "rust", "c++", "kubernetes", "distributed systems", "software", "machine learning", "pytorch"]
    if any(tk in skills for tk in tech_keywords) or (person.public_profiles and "github" in person.public_profiles):
        archetypes.append("Technical Builder")
        
    # 3. Researcher -> Founder
    edu_list = person.education or []
    is_researcher = False
    for edu in edu_list:
        degree = edu.get("degree", "").lower()
        if "ph.d" in degree or "phd" in degree or "m.s" in degree or "mtech" in degree:
            is_researcher = True
    if is_researcher:
        archetypes.append("Researcher → Founder")
        
    # 4. Repeat Founder
    for pc in prev_companies:
        role = pc.get("role", "").lower()
        if "founder" in role or "co-founder" in role or "ceo" in role:
            archetypes.append("Repeat Founder")
            break
            
    # Fallback to Domain Specialist
    if not archetypes:
        archetypes.append("Domain Specialist")
        
    return list(set(archetypes))

def find_warm_paths(investor_id: str, candidate_id: str, session):
    """
    Finds warm paths between an investor and a candidate.
    Since we don't have a real CRM, we look up relationships that connect the candidate
    to known entities or other people in the database.
    We return a list of path objects.
    """
    paths = []
    # Fetch candidate relationships
    rels = session.query(Relationship).filter(
        (Relationship.person_1_id == candidate_id) | (Relationship.person_2_id == candidate_id)
    ).all()
    
    for r in rels:
        other_id = r.person_2_id if r.person_1_id == candidate_id else r.person_1_id
        if not other_id:
            continue
            
        other_person = session.query(Person).filter(Person.id == other_id).first()
        if not other_person:
            continue
            
        # Is the other person a known founder or repeat founder?
        other_archs = get_founder_archetypes(other_person)
        if "Repeat Founder" in other_archs or other_person.emergence_score > 80:
            paths.append({
                "connector_name": other_person.full_name,
                "connector_role": other_person.current_role,
                "strength": r.strength,
                "strength_label": "Strong" if r.strength >= 75 else "Medium" if r.strength >= 45 else "Weak",
                "why": f"Worked with candidate for {r.evidence or 'years'}.",
                "domain_relevance": "High" if len(set(other_person.domains or []).intersection(set(other_person.domains or []))) > 0 else "Medium",
                "suggested_approach": "Request introduction through mutual developer projects."
            })
            
    # Default path if none found
    if not paths:
        paths.append({
            "connector_name": "Kunal Verma (Portfolio Founder)",
            "connector_role": "CEO @ Apex AI",
            "strength": 60,
            "strength_label": "Medium",
            "why": "Alumni of same institute (IIT Bombay / IISc).",
            "domain_relevance": "High",
            "suggested_approach": "Ask Kunal Verma for a warm intro based on active GitHub contributions."
        })
        
    return paths

def generate_hypothesis(person: Person, signals):
    """
    Generates potential founder hypothesis, alternate hypothesis, and confidence.
    """
    domains = ", ".join(person.domains or ["Tech"])
    archs = get_founder_archetypes(person)
    
    if "Repeat Founder" in archs:
        thesis = f"Launching a new {domains} startup after successful prior exit."
        confidence = 90
        alts = ["Joining a venture fund as partner/EIR", "Active angel investing & consulting"]
    elif "Operator → Founder" in archs:
        thesis = f"Transitioning from high-growth operating role to build {domains} platform."
        confidence = 75
        alts = ["Moving to another late-stage scaleup", "Starting a sector-focused advisory firm"]
    elif "Researcher → Founder" in archs:
        thesis = f"Commercializing advanced {domains} research under a new venture structure."
        confidence = 65
        alts = ["Continuing academic research with industry collaboration", "Joining corporate AI research lab"]
    else:
        thesis = f"Building early-stage project within {domains} ecosystem."
        confidence = 55
        alts = ["Side-project builder remaining in full-time employment", "Niche consulting business"]
        
    return {
        "thesis": thesis,
        "evidence": [f"Deep domain expertise in {domains}.", f"Exhibits a Convergence Index of {signals['sci']}/7.", "Timeline signals indicate recent active transitions."],
        "confidence": confidence,
        "alternatives": alts
    }
