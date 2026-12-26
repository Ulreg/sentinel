import asyncio
import os
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from .database import Base, engine, get_db
from .models import Company, Observation, Opportunity
from .schemas import CompanyCreate, CompanyOut, ObservationOut, OpportunityOut
from .research import research_website
from .scoring import calculate_scores, build_opportunities
from .ai import summarize_with_ollama
from fastapi.middleware.cors import CORSMiddleware

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SENTINEL API",
    version="0.1.0",
    description="Company-first pentest lead intelligence MVP"
)

cors_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok", "product": "SENTINEL", "version": "0.1.0"}

@app.post("/companies", response_model=CompanyOut)
def create_company(payload: CompanyCreate, db: Session = Depends(get_db)):
    existing = db.scalar(select(Company).where(Company.cvr_number == payload.cvr_number))
    if existing:
        raise HTTPException(409, "CVR number already exists")
    company = Company(**payload.model_dump())
    db.add(company); db.commit(); db.refresh(company)
    return company

@app.get("/companies", response_model=list[CompanyOut])
def list_companies(db: Session = Depends(get_db)):
    return list(db.scalars(select(Company).order_by(Company.created_at.desc())).all())

@app.get("/companies/{company_id}", response_model=CompanyOut)
def get_company(company_id: int, db: Session = Depends(get_db)):
    company = db.get(Company, company_id)
    if not company: raise HTTPException(404, "Company not found")
    return company

@app.post("/companies/{company_id}/research")
async def run_research(company_id: int, db: Session = Depends(get_db)):
    company = db.get(Company, company_id)
    if not company: raise HTTPException(404, "Company not found")
    if not company.website: raise HTTPException(400, "Company has no website")
    try:
        found, final_url = await research_website(company.website)
    except Exception as exc:
        raise HTTPException(400, f"Website research failed: {exc}")
    for signal, description, confidence in found:
        db.add(Observation(company_id=company.id, signal_type=signal, description=description,
                           classification="observed_fact", confidence=confidence, source_url=final_url))
    db.commit()
    observations = list(db.scalars(select(Observation).where(Observation.company_id == company.id)).all())
    fit, intent, confidence = calculate_scores(company, observations)
    for old in db.scalars(select(Opportunity).where(Opportunity.company_id == company.id)).all():
        db.delete(old)
    for item in build_opportunities(observations, fit, intent, confidence):
        db.add(Opportunity(company_id=company.id, **item))
    db.commit()
    ai = await asyncio.to_thread(summarize_with_ollama, company.company_name, [
        {"signal_type": o.signal_type, "description": o.description, "classification": o.classification}
        for o in observations
    ])
    return {"company_id": company.id, "observations_added": len(found),
            "company_fit_score": fit, "buying_intent_score": intent,
            "confidence_score": confidence, "ai": ai}

@app.get("/companies/{company_id}/observations", response_model=list[ObservationOut])
def get_observations(company_id: int, db: Session = Depends(get_db)):
    if not db.get(Company, company_id): raise HTTPException(404, "Company not found")
    return list(db.scalars(select(Observation).where(Observation.company_id == company_id).order_by(Observation.observed_at.desc())).all())

@app.get("/companies/{company_id}/opportunities", response_model=list[OpportunityOut])
def get_opportunities(company_id: int, db: Session = Depends(get_db)):
    if not db.get(Company, company_id): raise HTTPException(404, "Company not found")
    return list(db.scalars(select(Opportunity).where(Opportunity.company_id == company_id)).all())

@app.get("/companies/{company_id}/report")
async def company_report(company_id: int, db: Session = Depends(get_db)):
    company = db.get(Company, company_id)
    if not company: raise HTTPException(404, "Company not found")
    observations = list(db.scalars(select(Observation).where(Observation.company_id == company.id)).all())
    opportunities = list(db.scalars(select(Opportunity).where(Opportunity.company_id == company.id)).all())
    fit, intent, confidence = calculate_scores(company, observations)
    ai = await asyncio.to_thread(summarize_with_ollama, company.company_name, [
        {"signal_type": o.signal_type, "description": o.description, "source_url": o.source_url}
        for o in observations
    ])
    return {"company": {"id": company.id, "cvr_number": company.cvr_number,
            "company_name": company.company_name, "website": company.website,
            "industry": company.industry, "employee_count": company.employee_count, "city": company.city},
            "scores": {"company_fit": fit, "buying_intent": intent, "confidence": confidence},
            "opportunities": [{"service_type": o.service_type, "fit_score": o.fit_score,
             "buying_intent_score": o.buying_intent_score, "confidence_score": o.confidence_score,
             "rationale": o.rationale} for o in opportunities],
            "observations": [{"signal_type": o.signal_type, "description": o.description,
             "classification": o.classification, "confidence": o.confidence, "source_url": o.source_url,
             "observed_at": o.observed_at.isoformat()} for o in observations],
            "ai_analysis": ai}
