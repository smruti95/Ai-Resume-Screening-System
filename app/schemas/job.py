"""
Job Pydantic schemas
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class JobBase(BaseModel):
    title: str
    description: str
    experience_required: int

class JobCreate(JobBase):
    required_skills: List[str]
    salary_range: str
    location: str

class Job(JobBase):
    id: int
    recruiter_id: int
    required_skills: List[str]
    salary_range: str
    location: str
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class JobUpdate(BaseModel):
    title: Optional[str]
    description: Optional[str]
    status: Optional[str]
