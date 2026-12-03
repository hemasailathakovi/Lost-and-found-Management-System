from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class NotificationResponse(BaseModel):
    id: Optional[int]
    user_id: int
    title: str
    message: str
    item_id: Optional[int] = None
    claim_id: Optional[int] = None
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True
