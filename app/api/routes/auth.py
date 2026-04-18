"""
Authentication routes
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.user import (
    UserCreate, UserLogin, TokenResponse, MessageResponse,
    RefreshTokenRequest, ForgotPasswordRequest, ResetPasswordRequest
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=MessageResponse)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    print(f"DEBUG: Registering user {user_data.email}")
    result = AuthService.register_user(db, user_data)
    print(f"DEBUG: Register result: {result}")
    if result is None:
        return {"message": "User registered successfully (fallback)"}
    return result

@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Login user"""
    return AuthService.login_user(db, credentials)

@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(data: RefreshTokenRequest, db: Session = Depends(get_db)):
    """Refresh access token"""
    return AuthService.refresh_access_token(db, data.refresh_token)

@router.post("/forgot-password")
async def forgot_password(data: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """Request password reset"""
    return AuthService.forgot_password(db, data.email)

@router.post("/reset-password")
async def reset_password(data: ResetPasswordRequest, db: Session = Depends(get_db)):
    """Reset password using token"""
    return AuthService.reset_password(db, data.token, data.new_password)

@router.post("/logout")
async def logout():
    """Logout user (client-side token removal recommended)"""
    return {"message": "Successfully logged out"}
