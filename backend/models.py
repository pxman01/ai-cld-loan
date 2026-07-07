from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime

class ApplicantProfile(BaseModel):
    age: int = Field(..., ge=18, le=120)
    income: float = Field(..., gt=0)
    employment_type: str = Field(..., pattern=r'^(Full-time|Part-time|Self-employed|Retired)$')

class CreditInfo(BaseModel):
    credit_score: int = Field(..., ge=300, le=850)

class LoanDetails(BaseModel):
    loan_amount: float = Field(..., gt=0, le=10000000)
    tenure_months: int = Field(..., ge=6, le=360)

class Liabilities(BaseModel):
    existing_debts: float = Field(default=0, ge=0)
    monthly_obligations: float = Field(default=0, ge=0)

class Location(BaseModel):
    city: str = Field(..., min_length=1)
    state: str = Field(..., min_length=2, max_length=2)

class LoanApplicationRequest(BaseModel):
    applicant_id: str
    applicant_profile: ApplicantProfile
    credit_info: CreditInfo
    loan_details: LoanDetails
    liabilities: Liabilities
    location: Location
    application_timestamp: str

class ApplicationStatus(BaseModel):
    application_id: str
    applicant_id: str
    status: str
    created_at: datetime
    updated_at: datetime
    risk_score: Optional[float] = None
    recommendation: Optional[str] = None
    processing_stage: str

class ValidationResult(BaseModel):
    is_valid: bool
    errors: List[str] = []
    warnings: List[str] = []

class AssessmentResult(BaseModel):
    application_id: str
    risk_level: str
    risk_score: float
    recommendation: str
    factors: List[str]
