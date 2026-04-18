"""
Candidate Pydantic schemas
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class CandidateBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: str

class CandidateCreate(CandidateBase):
    skills: List[str]
    experience_years: int

class Candidate(CandidateBase):
    id: int
    user_id: int
    skills: List[str]
    experience_years: int
    summary: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class CandidateUpdate(BaseModel):
    skills: Optional[List[str]]
    experience_years: Optional[int]
    summary: Optional[str]
