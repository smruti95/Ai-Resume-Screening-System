"""
Resume routes
"""
import os
import json
import shutil
from fastapi import APIRouter, File, UploadFile, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_user
from app.schemas.resume import Resume, ResumeCreate
from app.models.resume import Resume as ResumeModel
from app.models.candidate import Candidate as CandidateModel
from app.services.parser import ResumeParser

router = APIRouter(prefix="/resumes", tags=["resumes"])

UPLOAD_DIR = "storage/resumes"

@router.post("/upload", response_model=Resume)
async def upload_resume(
    file: UploadFile = File(...),
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload and parse a resume"""
    # Check if user has a candidate profile
    candidate = db.query(CandidateModel).filter(CandidateModel.user_id == current_user_id).first()
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must create a candidate profile before uploading a resume"
        )

    # Ensure upload directory exists
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)

    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Parse resume
    parsed_results = ResumeParser.parse_resume(file_path)
    
    db_resume = ResumeModel(
        candidate_id=candidate.id,
        file_path=file_path,
        file_name=file.filename,
        raw_text=parsed_results.get("raw_text", ""),
        parsed_data=json.dumps(parsed_results)
    )
    db.add(db_resume)
    db.commit()
    db.refresh(db_resume)
    
    result = db_resume.__dict__.copy()
    result["parsed_data"] = json.loads(db_resume.parsed_data)
    return result

@router.get("/{resume_id}", response_model=Resume)
async def get_resume(
    resume_id: int,
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get resume details"""
    db_resume = db.query(ResumeModel).filter(ResumeModel.id == resume_id).first()
    if not db_resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    # Check if user owns the resume (via candidate profile)
    candidate = db.query(CandidateModel).filter(CandidateModel.id == db_resume.candidate_id).first()
    if not candidate or candidate.user_id != current_user_id:
         raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this resume"
        )

    result = db_resume.__dict__.copy()
    result["parsed_data"] = json.loads(db_resume.parsed_data) if db_resume.parsed_data else {}
    return result

@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_resume(
    resume_id: int,
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete resume"""
    db_resume = db.query(ResumeModel).filter(ResumeModel.id == resume_id).first()
    if not db_resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )

    candidate = db.query(CandidateModel).filter(CandidateModel.id == db_resume.candidate_id).first()
    if not candidate or candidate.user_id != current_user_id:
         raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this resume"
        )

    # Delete file
    if os.path.exists(db_resume.file_path):
        os.remove(db_resume.file_path)

    db.delete(db_resume)
    db.commit()
    return None
