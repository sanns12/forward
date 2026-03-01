from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field
from .base import PyObjectId

class PlacementArchive(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    company: str
    role: str
    year: int
    
    student_name: str
    student_branch: str
    student_cgpa: float
    
    topics_discussed: List[str] = []
    interview_experience: str
    preparation_tips: Optional[str] = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        populate_by_name = True