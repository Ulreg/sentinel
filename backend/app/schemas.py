from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

class CompanyCreate(BaseModel):
    cvr_number: str = Field(pattern=r"^\d{8}$")
    company_name: str = Field(min_length=2, max_length=255)
    website: str | None = None
    industry: str | None = None
    employee_count: int | None = Field(default=None, ge=0)
    city: str | None = None

class CompanyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    cvr_number: str
    company_name: str
    website: str | None
    industry: str | None
    employee_count: int | None
    city: str | None
    company_status: str

class ObservationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    signal_type: str
    description: str
    classification: str
    confidence: float
    source_url: str
    observed_at: datetime

class OpportunityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    service_type: str
    fit_score: int
    buying_intent_score: int
    confidence_score: int
    rationale: str
    status: str
