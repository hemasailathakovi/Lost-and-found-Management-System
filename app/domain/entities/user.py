from enum import Enum
from datetime import datetime
from typing import Optional


class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"


class User:
    def __init__(
        self,
        id: Optional[int],
        name: str,
        email: str,
        password_hash: str,
        role: UserRole = UserRole.USER,
        photo_path: Optional[str] = None,
        created_at: Optional[datetime] = None
    ):
        self.id = id
        self.name = name
        self.email = email
        self.password_hash = password_hash
        self.role = role
        self.photo_path = photo_path
        self.created_at = created_at or datetime.utcnow()
