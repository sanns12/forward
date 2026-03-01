from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
from .base import PyObjectId

class Opportunity(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    title: str
    company: str
    role: str
    description: str
    required_skills: List[str] = []
    eligibility_criteria: Dict[str, Any] = {
        "min_cgpa": 0.0,
        "branches": [],
        "allowed_years": [3, 4]
    }
    
    type: str  # "internship" or "placement"
    location: Optional[str] = None
    stipend_salary: Optional[str] = None
    
    application_deadline: Optional[datetime] = None
    is_active: bool = True
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        populate_by_name = True

class Application(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    student_id: str
    opportunity_id: str
    status: str = "Applied"  # "Applied", "Shortlisted", "Selected", "Rejected"
    applied_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        populate_by_name = True