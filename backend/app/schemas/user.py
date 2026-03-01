from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: str
    role: str = "student"

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: str
    email: EmailStr
    username: str
    full_name: str
    role: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Student Profile Schemas
class Internship(BaseModel):
    company: str
    role: str
    duration: str
    description: Optional[str] = None

class Project(BaseModel):
    title: str
    description: str
    technologies: List[str] = []
    link: Optional[str] = None

class StudentProfileBase(BaseModel):
    branch: str
    year: int = Field(ge=3, le=4)
    cgpa: float = Field(ge=0, le=10)
    skills: List[str] = []
    internships: List[Internship] = []
    projects: List[Project] = []
    certifications: List[str] = []
    placement_status: str = "Not Placed"

class StudentProfileCreate(StudentProfileBase):
    pass

class StudentProfileUpdate(BaseModel):
    branch: Optional[str] = None
    year: Optional[int] = Field(None, ge=3, le=4)
    cgpa: Optional[float] = Field(None, ge=0, le=10)
    skills: Optional[List[str]] = None
    internships: Optional[List[Internship]] = None
    projects: Optional[List[Project]] = None
    certifications: Optional[List[str]] = None
    placement_status: Optional[str] = None
    placed_company: Optional[str] = None
    placed_role: Optional[str] = None
    placed_package: Optional[float] = None

class StudentProfileResponse(StudentProfileBase):
    id: str
    user_id: str
    readiness_score: Optional[float] = None
    recommended_roles: List[str] = []
    placed_company: Optional[str] = None
    placed_role: Optional[str] = None
    placed_package: Optional[float] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True