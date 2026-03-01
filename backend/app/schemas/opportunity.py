from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class OpportunityBase(BaseModel):
    title: str
    company: str
    role: str
    description: str
    required_skills: List[str] = []
    eligibility_criteria: Dict[str, Any] = {}
    type: str
    location: Optional[str] = None
    stipend_salary: Optional[str] = None
    application_deadline: Optional[datetime] = None

class OpportunityCreate(OpportunityBase):
    pass

class OpportunityUpdate(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    role: Optional[str] = None
    description: Optional[str] = None
    required_skills: Optional[List[str]] = None
    eligibility_criteria: Optional[Dict[str, Any]] = None
    type: Optional[str] = None
    location: Optional[str] = None
    stipend_salary: Optional[str] = None
    application_deadline: Optional[datetime] = None
    is_active: Optional[bool] = None

class OpportunityResponse(OpportunityBase):
    id: str
    is_active: bool
    created_by: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class ApplicationCreate(BaseModel):
    student_id: str
    opportunity_id: str

class ApplicationResponse(BaseModel):
    id: str
    student_id: str
    opportunity_id: str
    status: str
    applied_at: datetime
    
    class Config:
        from_attributes = True