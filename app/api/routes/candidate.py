"""
Candidate routes
"""
import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_user
from app.schemas.candidate import Candidate, CandidateCreate, CandidateUpdate
from app.models.candidate import Candidate as CandidateModel
from app.models.user import User as UserModel

router = APIRouter(prefix="/candidates", tags=["candidates"])

@router.post("/", response_model=Candidate)
async def create_candidate(
    candidate_data: CandidateCreate,
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create candidate profile"""
    # Check if user exists and is a candidate
    user = db.query(UserModel).filter(UserModel.id == current_user_id).first()
    if not user or user.user_type != "candidate":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only candidates can create a candidate profile"
        )

    # Check if profile already exists
    existing_candidate = db.query(CandidateModel).filter(CandidateModel.user_id == current_user_id).first()
    if existing_candidate:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Candidate profile already exists for this user"
        )

    db_candidate = CandidateModel(
        **candidate_data.model_dump(exclude={"skills"}),
        user_id=current_user_id,
        skills=json.dumps(candidate_data.skills)
    )
    db.add(db_candidate)
    db.commit()
    db.refresh(db_candidate)
    
    # Convert skills back to list for response
    result = db_candidate.__dict__.copy()
    result["skills"] = json.loads(db_candidate.skills)
    return result

@router.get("/{candidate_id}", response_model=Candidate)
async def get_candidate(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    """Get candidate details"""
    db_candidate = db.query(CandidateModel).filter(CandidateModel.id == candidate_id).first()
    if not db_candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    
    result = db_candidate.__dict__.copy()
    result["skills"] = json.loads(db_candidate.skills) if db_candidate.skills else []
    return result

@router.put("/{candidate_id}", response_model=Candidate)
async def update_candidate(
    candidate_id: int,
    candidate_data: CandidateUpdate,
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update candidate profile"""
    db_candidate = db.query(CandidateModel).filter(CandidateModel.id == candidate_id).first()
    if not db_candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    
    if db_candidate.user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this profile"
        )

    update_data = candidate_data.model_dump(exclude_unset=True)
    if "skills" in update_data:
        update_data["skills"] = json.dumps(update_data["skills"])

    for key, value in update_data.items():
        setattr(db_candidate, key, value)

    db.commit()
    db.refresh(db_candidate)
    
    result = db_candidate.__dict__.copy()
    result["skills"] = json.loads(db_candidate.skills) if db_candidate.skills else []
    return result
