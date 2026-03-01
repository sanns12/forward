from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, EmailStr
from .base import PyObjectId

class User(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    email: EmailStr
    username: str
    full_name: str
    hashed_password: str
    role: str = "student"  # "student" or "admin"
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        populate_by_name = True

class StudentProfile(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    user_id: str
    
    # Academic Info
    branch: str
    year: int
    cgpa: float
    
    # Skills & Experience
    skills: List[str] = []
    internships: List[Dict[str, Any]] = []
    projects: List[Dict[str, Any]] = []
    certifications: List[str] = []
    
    # Placement Status
    placement_status: str = "Not Placed"
    placed_company: Optional[str] = None
    placed_role: Optional[str] = None
    placed_package: Optional[float] = None
    
    # ML Predictions (will be used in Week 2)
    readiness_score: Optional[float] = None
    recommended_roles: List[str] = []
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        populate_by_name = True