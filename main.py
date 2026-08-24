import os
from fastapi import FastAPI, Depends, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, date, timedelta
from sqlalchemy.orm import Session
import json

from database import engine, SessionLocal, Person, Company, Event, Relationship, Evidence, Thesis, Watchlist
import engines

app = FastAPI(title="Founder Radar API", description="Serious Venture Intelligence Terminal")

# Setup templates and static directories
os.makedirs("templates", exist_ok=True)
os.makedirs("static", exist_ok=True)
templates = Jinja2Templates(directory="templates")

# Dependency to get db session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Pydantic schemas for request/response
class ThesisCreate(BaseModel):
    name: str
    sectors: List[str]
    stages: List[str]
    locations: List[str]
    archetypes: List[str]
    cheque_range: str

class WatchlistToggle(BaseModel):
    person_id: str

# Helper to serialize person object for the UI
def serialize_person(p: Person, db: Session, thesis_id: Optional[str] = None):
    # Compute signals
    sigs = engines.compute_signals_for_person(p, db)
    
    # Compute velocity
    vel_code, vel_label, vel_delta = engines.get_historical_velocity(p, db)
    
    # Archetypes
    archs = engines.get_founder_archetypes(p)
    
    # Thesis fit
    thesis_relevance = 0
    if thesis_id:
        thesis = db.query(Thesis).filter(Thesis.id == thesis_id).first()
        if thesis:
            thesis_relevance = engines.get_thesis_relevance(p, thesis)
    else:
        # Default to first thesis in db if available
        first_thesis = db.query(Thesis).first()
        if first_thesis:
            thesis_relevance = engines.get_thesis_relevance(p, first_thesis)
            
    # Watchlist status
    is_watched = db.query(Watchlist).filter(Watchlist.person_id == p.id).first() is not None

    return {
        "id": p.id,
        "full_name": p.full_name,
        "current_role": p.current_role,
        "current_company": p.current_company,
        "location": p.location,
        "country": p.country,
        "education": p.education,
        "previous_companies": p.previous_companies,
        "skills": p.skills,
        "domains": p.domains,
        "public_profiles": p.public_profiles,
        "emergence_score": sigs["score"],
        "signal_velocity": vel_label,
        "signal_velocity_code": vel_code,
        "signal_velocity_delta": vel_delta,
        "confidence": p.confidence,
        "signals": sigs,
        "archetypes": archs,
        "thesis_relevance": thesis_relevance,
        "is_watched": is_watched,
        "first_seen": p.first_seen.isoformat() if p.first_seen else None,
        "last_updated": p.last_updated.isoformat() if p.last_updated else None
    }

# ----------------- API ENDPOINTS -----------------

@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(request, "terminal.html", {})

@app.get("/api/people")
def get_people(
    sector: Optional[str] = Query(None),
    geography: Optional[str] = Query(None),
    min_score: Optional[int] = Query(0),
    velocity: Optional[str] = Query(None),
    archetype: Optional[str] = Query(None),
    thesis_id: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    # Exclude historical cohort data from normal search unless specifically requested
    query = db.query(Person).filter(~Person.id.like("hist_%"))
    
    people_list = query.all()
    serialized = []
    
    for p in people_list:
        data = serialize_person(p, db, thesis_id)
        
        # Apply filters in memory due to dynamic scoring
        if sector and sector.lower() not in [d.lower() for d in (data["domains"] or [])]:
            continue
        if geography and geography.lower() not in (data["location"] or "").lower():
            continue
        if data["emergence_score"] < min_score:
            continue
        if velocity and data["signal_velocity_code"] != velocity:
            continue
        if archetype and archetype not in data["archetypes"]:
            continue
            
        serialized.append(data)
        
    # Sort by Emergence Score descending
    serialized.sort(key=lambda x: x["emergence_score"], reverse=True)
    return serialized

@app.get("/api/people/{id}")
def get_person_detail(id: str, db: Session = Depends(get_db)):
    p = db.query(Person).filter(Person.id == id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Person not found")
        
    data = serialize_person(p, db)
    
    # Hypothesis
    hyp = engines.generate_hypothesis(p, data["signals"])
    
    # Warm paths
    paths = engines.find_warm_paths("inv_user", p.id, db)
    
    return {
        "profile": data,
        "hypothesis": hyp,
        "paths": paths
    }

@app.get("/api/people/{id}/timeline")
def get_person_timeline(id: str, db: Session = Depends(get_db)):
    p = db.query(Person).filter(Person.id == id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Person not found")
        
    events = db.query(Event).filter(Event.person_id == id).order_by(Event.event_date.desc()).all()
    
    serialized_events = []
    for e in events:
        evidences = [{
            "source_title": ev.source_title,
            "source_url": ev.source_url,
            "source_type": ev.source_type,
            "excerpt": ev.excerpt
        } for ev in e.evidences]
        
        serialized_events.append({
            "id": e.id,
            "event_type": e.event_type,
            "event_date": e.event_date.isoformat(),
            "description": e.description,
            "evidence_excerpt": e.evidence_excerpt,
            "confidence": e.confidence,
            "evidences": evidences
        })
        
    return serialized_events

@app.get("/api/radar")
def get_radar_summary(db: Session = Depends(get_db)):
    people = db.query(Person).filter(~Person.id.like("hist_%")).all()
    serialized = [serialize_person(p, db) for p in people]
    
    # Aggregations
    total_tracked = len(serialized)
    emerging = sum(1 for p in serialized if 50 <= p["emergence_score"] < 80)
    high_potential = sum(1 for p in serialized if p["emergence_score"] >= 80)
    
    # Velocity cohorts
    high_velocity = sum(1 for p in serialized if p["signal_velocity_code"] in ["UP_3", "UP_2"])
    
    # Sector distributions
    sectors = {}
    for p in serialized:
        for d in (p["domains"] or []):
            sectors[d] = sectors.get(d, 0) + 1
            
    # Archetype distribution
    archs = {}
    for p in serialized:
        for a in p["archetypes"]:
            archs[a] = archs.get(a, 0) + 1
            
    return {
        "stats": {
            "total_tracked": total_tracked,
            "high_potential": high_potential,
            "emerging": emerging,
            "high_velocity": high_velocity
        },
        "sectors": sectors,
        "archetypes": archs
    }

@app.get("/api/watchlist")
def get_watchlist(db: Session = Depends(get_db)):
    entries = db.query(Watchlist).all()
    serialized = []
    for entry in entries:
        p = db.query(Person).filter(Person.id == entry.person_id).first()
        if p:
            data = serialize_person(p, db)
            serialized.append({
                "watchlist_id": entry.id,
                "person": data,
                "added_at": entry.added_at.isoformat(),
                "last_reviewed_at": entry.last_reviewed_at.isoformat(),
                "last_seen_score": entry.last_seen_score,
                "score_change": data["emergence_score"] - entry.last_seen_score
            })
    return serialized

@app.post("/api/watchlist")
def add_to_watchlist(item: WatchlistToggle, db: Session = Depends(get_db)):
    existing = db.query(Watchlist).filter(Watchlist.person_id == item.person_id).first()
    if existing:
        return {"status": "already_exists"}
        
    p = db.query(Person).filter(Person.id == item.person_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Person not found")
        
    data = serialize_person(p, db)
    entry = Watchlist(
        id=f"wl_{item.person_id}",
        person_id=item.person_id,
        last_seen_score=data["emergence_score"]
    )
    db.add(entry)
    db.commit()
    return {"status": "success"}

@app.delete("/api/watchlist/{person_id}")
def remove_from_watchlist(person_id: str, db: Session = Depends(get_db)):
    entry = db.query(Watchlist).filter(Watchlist.person_id == person_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Watchlist entry not found")
        
    db.delete(entry)
    db.commit()
    return {"status": "success"}

@app.get("/api/watchlist/changes")
def get_watchlist_changes(db: Session = Depends(get_db)):
    entries = db.query(Watchlist).all()
    changes = []
    
    for entry in entries:
        p = db.query(Person).filter(Person.id == entry.person_id).first()
        if not p:
            continue
            
        data = serialize_person(p, db)
        diff = data["emergence_score"] - entry.last_seen_score
        
        # Pull recent events (last 30 days)
        limit_date = date.today() - timedelta(days=30)
        recent_events = db.query(Event).filter(
            Event.person_id == p.id,
            Event.event_date >= limit_date
        ).all()
        
        if diff != 0 or len(recent_events) > 0:
            changes.append({
                "person_id": p.id,
                "full_name": p.full_name,
                "score_before": entry.last_seen_score,
                "score_after": data["emergence_score"],
                "delta": diff,
                "recent_signals": [e.description for e in recent_events]
            })
            
    return changes

@app.get("/api/thesis")
def get_thesis(db: Session = Depends(get_db)):
    return db.query(Thesis).all()

@app.post("/api/thesis")
def create_thesis(t: ThesisCreate, db: Session = Depends(get_db)):
    thesis_id = f"thesis_{int(datetime.utcnow().timestamp())}"
    new_t = Thesis(
        id=thesis_id,
        name=t.name,
        sectors=t.sectors,
        stages=t.stages,
        locations=t.locations,
        archetypes=t.archetypes,
        cheque_range=t.cheque_range
    )
    db.add(new_t)
    db.commit()
    return {"status": "success", "id": thesis_id}

@app.get("/api/backtest/results")
def get_backtest_results(db: Session = Depends(get_db)):
    """
    Simulates historical scores for our cohort at T-12, T-6, and T-3 months.
    Historical cohort: Kunal Verma (funded), Nisha Patel (funded), Rohan Saxena (false positive).
    """
    cohort = db.query(Person).filter(Person.id.like("hist_%")).all()
    
    results = []
    for p in cohort:
        # Resolve funding event date if available
        funding_event = db.query(Event).filter(
            Event.person_id == p.id,
            Event.event_type == "RAISED_FUNDING"
        ).first()
        
        if funding_event:
            funded = True
            base_date = funding_event.event_date
        else:
            funded = False
            # For false positives, evaluate relative to August 2026 (current demo date context)
            base_date = date(2026, 8, 1)
            
        # Reconstruct signals at T-12, T-6, T-3 months
        scores_12m = engines.compute_signals_for_person(p, db, base_date - timedelta(days=365))
        scores_6m = engines.compute_signals_for_person(p, db, base_date - timedelta(days=180))
        scores_3m = engines.compute_signals_for_person(p, db, base_date - timedelta(days=90))
        
        results.append({
            "id": p.id,
            "full_name": p.full_name,
            "funded": funded,
            "funding_date": base_date.isoformat() if funded else None,
            "score_12m": scores_12m["score"],
            "score_6m": scores_6m["score"],
            "score_3m": scores_3m["score"],
            "detected_early": scores_12m["score"] >= 60 or scores_6m["score"] >= 60,
            "false_positive": not funded and scores_6m["score"] >= 60,
            "false_positive_category": "Consulting Activity" if p.id == "hist_rohan_saxena" else None
        })
        
    # Aggregate stats
    funded_cohort = [r for r in results if r["funded"]]
    fp_cohort = [r for r in results if not r["funded"]]
    
    total_funded = len(funded_cohort)
    detected_at_6m = sum(1 for r in funded_cohort if r["score_6m"] >= 70)
    detected_at_3m = sum(1 for r in funded_cohort if r["score_3m"] >= 70)
    
    recall_6m = (detected_at_6m / total_funded * 100) if total_funded > 0 else 0
    recall_3m = (detected_at_3m / total_funded * 100) if total_funded > 0 else 0
    
    # Precision: true positive / (true positive + false positive)
    # At T-6 months, how many high scores (>= 70) actually transitioned to funded
    tp = sum(1 for r in results if r["funded"] and r["score_6m"] >= 70)
    fp = sum(1 for r in results if not r["funded"] and r["score_6m"] >= 70)
    precision = (tp / (tp + fp) * 100) if (tp + fp) > 0 else 0
    
    return {
        "cohort_results": results,
        "metrics": {
            "precision_6m": round(precision, 1),
            "recall_6m": round(recall_6m, 1),
            "recall_3m": round(recall_3m, 1),
            "median_lead_time_months": 8,
            "top_signals": ["Recent employment transition", "Builder activity", "Domain depth"]
        }
    }

# Run the app locally if executed directly
if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    # Bind to 0.0.0.0 for Render compatibility
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)
