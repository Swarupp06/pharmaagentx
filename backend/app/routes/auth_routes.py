"""
Pharma Agent - Authentication Routes
Endpoints for registration, login, and current user profile fetching.
"""
import uuid
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.user_schema import UserRegisterRequest, UserLoginRequest, TokenResponse, UserResponse
from app.core.security import verify_password, get_password_hash, create_access_token
from app.services.email_service import EmailService
from app.services.whatsapp_service import WhatsAppService

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserRegisterRequest, db: Session = Depends(get_db)):
    """
    Register a new patient account.
    Fires mock email/WhatsApp notifications upon success.
    """
    # 1. Check if email exists
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    # 2. Hash password
    hashed_password = get_password_hash(user_data.password)

    # 3. Generate Patient Code (e.g. PAT-A1B2)
    patient_code = f"PAT-{uuid.uuid4().hex[:4].upper()}"

    # 4. Create User (Default role -> patient)
    new_user = User(
        patient_code=patient_code,
        name=user_data.name,
        email=user_data.email,
        phone=user_data.phone,
        password_hash=hashed_password,
        age=user_data.age,
        gender=user_data.gender,
        role="patient",
        health_score=100
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # 5. Send mock notifications
    EmailService.send_welcome_email(new_user.email, new_user.name)
    if new_user.phone:
        WhatsAppService.send_welcome_message(new_user.phone, new_user.name)

    # 6. Generate JWT token
    access_token = create_access_token(subject=str(new_user.id))

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": new_user
    }


@router.post("/login", response_model=TokenResponse)
def login(login_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    Authenticate user and return a JWT access token.
    Accepts OAuth2 form data (username/password) used by Swagger UI.
    """
    # 1. Fetch user (OAuth2 uses 'username' for the identifying field, which is email here)
    user = db.query(User).filter(User.email == login_data.username).first()
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    # 2. Verify password
    if not verify_password(login_data.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    # 3. Create Token
    access_token = create_access_token(subject=str(user.id))

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }



@router.get("/me", response_model=UserResponse)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """
    Get profile of currently logged in user.
    """
    return current_user
