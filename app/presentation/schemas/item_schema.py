from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.domain.entities.item import ItemType, ItemStatus


class ItemCreate(BaseModel):
    item_type: ItemType
    name: str
    category: str
    description: str
    location: str
    date: datetime


class ItemUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    date: Optional[datetime] = None
    status: Optional[ItemStatus] = None


class ItemResponse(BaseModel):
    id: Optional[int]
    user_id: int
    item_type: ItemType
    name: str
    category: str
    description: str
    location: str
    date: datetime
    image_path: str
    status: ItemStatus
    created_at: datetime

    class Config:
        from_attributes = True
