from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from app.domain.entities.user import UserRole


class SendOTPRequest(BaseModel):
    email: str


class VerifyOTPRequest(BaseModel):
    email: str
    otp: str


class GoogleAuthRequest(BaseModel):
    credential: Optional[str] = None
    access_token: Optional[str] = None


class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    role: UserRole = UserRole.USER
    otp: Optional[str] = None
    photo_base64: Optional[str] = None


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: Optional[int]
    name: str
    email: str
    role: UserRole
    photo_path: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Optional[UserResponse] = None
