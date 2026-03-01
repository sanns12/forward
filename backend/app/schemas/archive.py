from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class PlacementArchiveBase(BaseModel):
    company: str
    role: str
    year: int
    student_name: str
    student_branch: str
    student_cgpa: float
    topics_discussed: List[str] = []
    interview_experience: str
    preparation_tips: Optional[str] = None

class PlacementArchiveCreate(PlacementArchiveBase):
    pass

class PlacementArchiveResponse(PlacementArchiveBase):
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True