import os
import uuid
import base64
import secrets
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.config import settings
from app.infrastructure.database.database import get_db
from app.infrastructure.database.models import UserModel
from app.infrastructure.repositories.user_repository_impl import SQLAlchemyUserRepository
from app.infrastructure.services.email_service import send_registration_otp, verify_registration_otp
from app.core.security import get_password_hash, verify_password, create_access_token, decode_access_token
from app.core.exceptions import UnauthorizedException, BadRequestException
from app.presentation.schemas.user_schema import (
    UserCreate,
    UserLogin,
    UserResponse,
    Token,
    SendOTPRequest,
    VerifyOTPRequest,
    GoogleAuthRequest
)
from app.domain.entities.user import User, UserRole

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])
security = HTTPBearer(auto_error=False)


def save_user_photo(photo_base64: Optional[str]) -> Optional[str]:
    """
    Decodes a base64 encoded photo and saves it to uploads/users/ directory.
    Returns relative path (e.g., uploads/users/user_xyz.jpg).
    """
    if not photo_base64 or not photo_base64.strip():
        return None
    try:
        data_str = photo_base64.strip()
        if "," in data_str:
            data_str = data_str.split(",", 1)[1]
        
        image_bytes = base64.b64decode(data_str)
        user_dir = os.path.join(settings.upload_dir, "users")
        os.makedirs(user_dir, exist_ok=True)
        
        filename = f"user_{uuid.uuid4().hex}.jpg"
        disk_path = os.path.join(user_dir, filename)
        
        with open(disk_path, "wb") as f:
            f.write(image_bytes)
            
        return os.path.join("uploads", "users", filename).replace("\\", "/")
    except Exception as e:
        print(f"[Auth Error] Failed to save user photo: {e}")
        return None


def get_current_user_id(token: str, db: Session) -> int:
    payload = decode_access_token(token)
    if not payload:
        raise UnauthorizedException("Invalid token")
    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Invalid token")
    return int(user_id)


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> Optional[User]:
    if not credentials:
        return None
    token = credentials.credentials
    payload = decode_access_token(token)
    if not payload:
        return None
    user_id = payload.get("sub")
    if not user_id:
        return None
    user_repo = SQLAlchemyUserRepository(db)
    return user_repo.find_by_id(int(user_id))


@router.post("/send-otp")
def send_otp(request: SendOTPRequest, db: Session = Depends(get_db)):
    """
    Sends a 6-digit OTP code to the requested email for account registration.
    Checks if email is already registered.
    """
    clean_email = request.email.strip().lower()
    if not clean_email:
        raise BadRequestException("Email address is required.")

    user_repo = SQLAlchemyUserRepository(db)
    existing_user = user_repo.find_by_email(clean_email)
    if existing_user:
        raise BadRequestException("This email is already registered. Please login instead.")

    send_registration_otp(clean_email)
    return {"message": "Verification OTP sent successfully. Please check your email inbox."}


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user: UserCreate, db: Session = Depends(get_db)):
    """
    Registers a new user with captured camera photo after verifying the 6-digit OTP.
    """
    clean_email = user.email.strip().lower()
    if not clean_email:
        raise BadRequestException("Email address is required.")
    
    if not user.otp or not user.otp.strip():
        raise BadRequestException("OTP verification code is required to register an account.")

    user_repo = SQLAlchemyUserRepository(db)
    existing_user = user_repo.find_by_email(clean_email)
    if existing_user:
        raise BadRequestException("This email is already registered. Please login.")

    # Verify OTP
    verify_registration_otp(clean_email, user.otp.strip())

    # Save photo if provided
    saved_photo_path = save_user_photo(user.photo_base64)

    password_hash = get_password_hash(user.password)
    new_user = user_repo.save(User(
        id=None,
        name=user.name.strip(),
        email=clean_email,
        password_hash=password_hash,
        role=user.role,
        photo_path=saved_photo_path
    ))
    return UserResponse(
        id=new_user.id,
        name=new_user.name,
        email=new_user.email,
        role=new_user.role,
        photo_path=new_user.photo_path,
        created_at=new_user.created_at
    )


@router.post("/login", response_model=Token)
def login(user: UserLogin, db: Session = Depends(get_db)):
    """
    Standard login with Email and Password. No OTP required.
    """
    clean_email = user.email.strip().lower()
    user_repo = SQLAlchemyUserRepository(db)
    db_user = user_repo.find_by_email(clean_email)
    if not db_user or not verify_password(user.password, db_user.password_hash):
        raise UnauthorizedException("Invalid email or password.")
    
    access_token = create_access_token(data={"sub": str(db_user.id)})
    return Token(
        access_token=access_token,
        user=UserResponse(
            id=db_user.id,
            name=db_user.name,
            email=db_user.email,
            role=db_user.role,
            photo_path=getattr(db_user, "photo_path", None),
            created_at=db_user.created_at
        )
    )


@router.get("/me", response_model=UserResponse)
def get_me(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
):
    user = get_current_user(credentials, db)
    if not user:
        raise UnauthorizedException("Not authenticated")
    return UserResponse(
        id=user.id,
        name=user.name,
        email=user.email,
        role=user.role,
        photo_path=user.photo_path,
        created_at=user.created_at
    )


@router.get("/config")
def get_auth_config():
    """
    Returns public authentication configuration for the frontend (e.g. Google Client ID).
    """
    return {
        "google_client_id": settings.google_client_id or ""
    }


@router.post("/google", response_model=Token)
def google_login(request: GoogleAuthRequest, db: Session = Depends(get_db)):
    """
    Logs in or registers a regular user via verified Google ID token.
    Stores login info and profile data in the database.
    """
    clean_email = None
    name = None
    picture = None

    if request.credential and request.credential.strip():
        token_str = request.credential.strip()
        id_info = None

        # First attempt: Google's official python verification library
        try:
            from google.oauth2 import id_token
            from google.auth.transport import requests as google_requests
            id_info = id_token.verify_oauth2_token(
                token_str,
                google_requests.Request(),
                settings.google_client_id if settings.google_client_id else None
            )
        except Exception as e:
            # Fallback attempt: Google tokeninfo endpoint
            try:
                import httpx
                resp = httpx.get(
                    f"https://oauth2.googleapis.com/tokeninfo?id_token={token_str}",
                    timeout=10.0
                )
                if resp.status_code == 200:
                    id_info = resp.json()
                    if settings.google_client_id and id_info.get("aud") != settings.google_client_id:
                        raise UnauthorizedException("Invalid Google Client ID audience.")
                else:
                    raise UnauthorizedException(f"Invalid Google token response: {resp.text}")
            except Exception as ex:
                raise UnauthorizedException(f"Google authentication failed: {str(ex)}")

        if not id_info:
            raise UnauthorizedException("Invalid Google credentials.")

        clean_email = id_info.get("email", "").strip().lower()
        name = id_info.get("name") or (clean_email.split("@")[0] if clean_email else "User")
        picture = id_info.get("picture")

    elif request.access_token and request.access_token.strip():
        import httpx
        access_tok = request.access_token.strip()
        try:
            resp = httpx.get(
                "https://www.googleapis.com/oauth2/v3/userinfo",
                headers={"Authorization": f"Bearer {access_tok}"},
                timeout=10.0
            )
            if resp.status_code != 200:
                raise UnauthorizedException("Failed to fetch user profile from Google with access token.")
            userinfo = resp.json()
            clean_email = userinfo.get("email", "").strip().lower()
            name = userinfo.get("name") or (clean_email.split("@")[0] if clean_email else "User")
            picture = userinfo.get("picture")
        except Exception as ex:
            raise UnauthorizedException(f"Google access token verification failed: {str(ex)}")
    else:
        raise BadRequestException("Google credential token or access token is required.")

    if not clean_email:
        raise BadRequestException("Google account did not return an email address.")

    user_repo = SQLAlchemyUserRepository(db)
    db_user = user_repo.find_by_email(clean_email)

    if not db_user:
        # Register new regular user
        random_pwd = secrets.token_urlsafe(32)
        password_hash = get_password_hash(random_pwd)
        db_user = user_repo.save(User(
            id=None,
            name=name,
            email=clean_email,
            password_hash=password_hash,
            role=UserRole.USER,
            photo_path=picture
        ))
    else:
        # Existing user: update avatar photo if currently not present
        if picture and not db_user.photo_path:
            raw_user = db.query(UserModel).filter(UserModel.id == db_user.id).first()
            if raw_user:
                raw_user.photo_path = picture
                db.commit()
                db.refresh(raw_user)
                db_user = user_repo._to_entity(raw_user)

    access_token = create_access_token(data={"sub": str(db_user.id)})
    return Token(
        access_token=access_token,
        user=UserResponse(
            id=db_user.id,
            name=db_user.name,
            email=db_user.email,
            role=db_user.role,
            photo_path=getattr(db_user, "photo_path", None),
            created_at=db_user.created_at
        )
    )
