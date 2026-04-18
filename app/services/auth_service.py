"""
Authentication service handling business logic for user auth
"""
from datetime import timedelta
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin
from app.core.security import (
    get_password_hash, verify_password, 
    create_access_token, create_refresh_token, decode_token
)
from app.services.email_service import EmailService

class AuthService:
    """Authentication and authorization business logic"""
    
    @staticmethod
    def register_user(db: Session, user_data: UserCreate):
        """Logic for user registration"""
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        new_user = User(
            email=user_data.email,
            username=user_data.username,
            hashed_password=get_password_hash(user_data.password),
            user_type=user_data.user_type
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        return {"message": "User registered successfully"}

    @staticmethod
    def login_user(db: Session, credentials: UserLogin):
        """Logic for user login"""
        user = db.query(User).filter(User.email == credentials.email).first()
        if not user or not verify_password(credentials.password, user.hashed_password):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        return AuthService._generate_tokens(user.id)

    @staticmethod
    def refresh_access_token(db: Session, refresh_token: str):
        """Exchange refresh token for new access/refresh tokens"""
        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        
        user_id = payload.get("sub")
        user = db.query(User).filter(User.id == int(user_id)).first()
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        
        return AuthService._generate_tokens(user.id)

    @staticmethod
    def forgot_password(db: Session, email: str):
        """Handle forgot password request"""
        user = db.query(User).filter(User.email == email).first()
        if user:
            reset_token = create_access_token(
                data={"sub": str(user.id), "type": "reset"},
                expires_delta=timedelta(minutes=15)
            )
            EmailService.send_password_reset_email(user.email, reset_token)
        
        # Always return success message for security
        return {"message": "If the email is registered, you will receive a reset link"}

    @staticmethod
    def reset_password(db: Session, token: str, new_password: str):
        """Handle password reset with token"""
        payload = decode_token(token)
        if not payload or payload.get("type") != "reset":
            raise HTTPException(status_code=400, detail="Invalid or expired reset token")
        
        user_id = payload.get("sub")
        user = db.query(User).filter(User.id == int(user_id)).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        user.hashed_password = get_password_hash(new_password)
        db.commit()
        return {"message": "Password reset successful"}

    @staticmethod
    def _generate_tokens(user_id: int):
        """Helper to generate both access and refresh tokens"""
        access_token = create_access_token(data={"sub": str(user_id)})
        refresh_token = create_refresh_token(data={"sub": str(user_id)})
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
