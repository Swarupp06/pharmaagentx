"""Pydantic schemas for User registration, login, and response."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


# ── Request schemas ───────────────────────────────────────────────────────────

class UserRegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    phone: Optional[str] = None
    password: str = Field(..., min_length=6)
    age: Optional[int] = None
    gender: Optional[str] = None


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


# ── Response schemas ──────────────────────────────────────────────────────────

class UserResponse(BaseModel):
    id: int
    patient_code: Optional[str]
    name: str
    email: str
    phone: Optional[str]
    age: Optional[int]
    gender: Optional[str]
    role: str
    health_score: int
    auto_refill_enabled: bool
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
