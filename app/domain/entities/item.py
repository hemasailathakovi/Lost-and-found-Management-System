from enum import Enum
from datetime import datetime
from typing import Optional


class ItemType(str, Enum):
    LOST = "lost"
    FOUND = "found"


class ItemStatus(str, Enum):
    ACTIVE = "active"
    CLAIMED = "claimed"
    RETURNED = "returned"


class Item:
    def __init__(
        self,
        id: Optional[int],
        user_id: int,
        item_type: ItemType,
        name: str,
        category: str,
        description: str,
        location: str,
        date: datetime,
        image_path: str,
        embedding: list[float],
        status: ItemStatus = ItemStatus.ACTIVE,
        created_at: Optional[datetime] = None
    ):
        self.id = id
        self.user_id = user_id
        self.item_type = item_type
        self.name = name
        self.category = category
        self.description = description
        self.location = location
        self.date = date
        self.image_path = image_path
        self.embedding = embedding
        self.status = status
        self.created_at = created_at or datetime.utcnow()
