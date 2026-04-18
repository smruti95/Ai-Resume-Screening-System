"""
Resume Pydantic schemas
"""
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class ResumeBase(BaseModel):
    file_name: str

class ResumeCreate(ResumeBase):
    pass

class Resume(ResumeBase):
    id: int
    candidate_id: int
    file_path: str
    raw_text: str
    parsed_data: Dict[str, Any]
    uploaded_at: datetime
    
    class Config:
        from_attributes = True

class ResumeUpdate(BaseModel):
    parsed_data: Dict[str, Any]
