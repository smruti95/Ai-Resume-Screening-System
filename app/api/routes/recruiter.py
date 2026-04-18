"""
Recruiter routes
"""
import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_user
from app.schemas.job import Job, JobCreate, JobUpdate
from app.models.job import Job as JobModel
from app.models.user import User as UserModel

router = APIRouter(prefix="/jobs", tags=["jobs"])

@router.post("/", response_model=Job)
async def create_job(
    job_data: JobCreate,
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create job posting"""
    # Check if user is a recruiter
    user = db.query(UserModel).filter(UserModel.id == current_user_id).first()
    if not user or user.user_type != "recruiter":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only recruiters can create job postings"
        )

    db_job = JobModel(
        **job_data.model_dump(exclude={"required_skills"}),
        recruiter_id=current_user_id,
        required_skills=json.dumps(job_data.required_skills)
    )
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    
    result = db_job.__dict__.copy()
    result["required_skills"] = json.loads(db_job.required_skills)
    return result

@router.get("/{job_id}", response_model=Job)
async def get_job(
    job_id: int,
    db: Session = Depends(get_db)
):
    """Get job details"""
    db_job = db.query(JobModel).filter(JobModel.id == job_id).first()
    if not db_job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job posting not found"
        )
    
    result = db_job.__dict__.copy()
    result["required_skills"] = json.loads(db_job.required_skills) if db_job.required_skills else []
    return result

@router.put("/{job_id}", response_model=Job)
async def update_job(
    job_id: int,
    job_data: JobUpdate,
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update job posting"""
    db_job = db.query(JobModel).filter(JobModel.id == job_id).first()
    if not db_job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job posting not found"
        )
    
    if db_job.recruiter_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this job posting"
        )

    update_data = job_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_job, key, value)

    db.commit()
    db.refresh(db_job)
    
    result = db_job.__dict__.copy()
    result["required_skills"] = json.loads(db_job.required_skills) if db_job.required_skills else []
    return result

@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_job(
    job_id: int,
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete job posting"""
    db_job = db.query(JobModel).filter(JobModel.id == job_id).first()
    if not db_job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job posting not found"
        )
    
    if db_job.recruiter_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this job posting"
        )

    db.delete(db_job)
    db.commit()
    return None
