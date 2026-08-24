import os
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Integer, DateTime, Date, Numeric, ForeignKey, JSON, Text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

# Check if running in cloud, default to local relative SQLite db
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///radar.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Person(Base):
    __tablename__ = 'people'
    
    id = Column(String, primary_key=True)
    full_name = Column(String, nullable=False)
    current_role = Column(String)
    current_company = Column(String)
    location = Column(String)
    country = Column(String)
    education = Column(JSON)  # List of dicts: [{"degree": "...", "school": "...", "year": ...}]
    previous_companies = Column(JSON)  # List of dicts: [{"company": "...", "role": "...", "years": ...}]
    skills = Column(JSON)  # List of strings
    domains = Column(JSON)  # List of strings
    public_profiles = Column(JSON)  # Dict: {"github": "...", "personal": "...", "linkedin": "..."}
    emergence_score = Column(Integer, default=0)
    signal_velocity = Column(String, default="STABLE")  # UP_3, UP_2, UP_1, STABLE, DOWN
    confidence = Column(String, default="MEDIUM")  # HIGH, MEDIUM, LOW
    first_seen = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    events = relationship("Event", back_populates="person", cascade="all, delete-orphan")
    watchlist_entry = relationship("Watchlist", back_populates="person", uselist=False, cascade="all, delete-orphan")

class Company(Base):
    __tablename__ = 'companies'
    
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    website = Column(String)
    sector = Column(String)
    sub_sector = Column(String)
    geography = Column(String)
    funding_stage = Column(String)  # STEALTH, PRE_SEED, SEED, SERIES_A, LATE_STAGE
    total_funding = Column(Numeric, default=0)
    known_investors = Column(JSON)  # List of strings
    employee_range = Column(String)
    founding_year = Column(Integer)

    # Relationships
    events = relationship("Event", back_populates="company")

class Event(Base):
    __tablename__ = 'events'
    
    id = Column(String, primary_key=True)
    person_id = Column(String, ForeignKey('people.id'), nullable=False)
    company_id = Column(String, ForeignKey('companies.id'), nullable=True)
    event_type = Column(String, nullable=False)  # JOINED_COMPANY, LEFT_COMPANY, LAUNCHED_PROJECT, etc.
    event_date = Column(Date, nullable=False)
    detection_date = Column(Date, nullable=False)
    description = Column(Text)
    evidence_excerpt = Column(Text)
    confidence = Column(String, default="MEDIUM")  # HIGH, MEDIUM, LOW
    
    # Relationships
    person = relationship("Person", back_populates="events")
    company = relationship("Company", back_populates="events")
    evidences = relationship("Evidence", back_populates="event", cascade="all, delete-orphan")

class Relationship(Base):
    __tablename__ = 'relationships'
    
    id = Column(String, primary_key=True)
    person_1_id = Column(String, ForeignKey('people.id'), nullable=False)
    person_2_id = Column(String, ForeignKey('people.id'), nullable=True)
    company_id = Column(String, ForeignKey('companies.id'), nullable=True)
    relationship_type = Column(String, nullable=False)  # WORKED_WITH, FOUNDED, ADVISED, etc.
    strength = Column(Integer, default=50)  # 1 to 100
    recency = Column(Date)
    evidence = Column(Text)

class Evidence(Base):
    __tablename__ = 'evidences'
    
    id = Column(String, primary_key=True)
    event_id = Column(String, ForeignKey('events.id'), nullable=False)
    source_url = Column(String)
    source_title = Column(String)
    source_type = Column(String)  # TIER_1, TIER_2, TIER_3
    date_accessed = Column(Date, nullable=False)
    excerpt = Column(Text)

    # Relationships
    event = relationship("Event", back_populates="evidences")

class Thesis(Base):
    __tablename__ = 'thesis'
    
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    sectors = Column(JSON)  # List of strings
    stages = Column(JSON)  # List of strings
    locations = Column(JSON)  # List of strings
    archetypes = Column(JSON)  # List of strings
    cheque_range = Column(String)  # e.g., "$2M-$8M"

class Watchlist(Base):
    __tablename__ = 'watchlist'
    
    id = Column(String, primary_key=True)
    person_id = Column(String, ForeignKey('people.id'), nullable=False)
    added_at = Column(DateTime, default=datetime.utcnow)
    last_reviewed_at = Column(DateTime, default=datetime.utcnow)
    last_seen_score = Column(Integer, default=0)

    # Relationships
    person = relationship("Person", back_populates="watchlist_entry")

def init_db():
    Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
