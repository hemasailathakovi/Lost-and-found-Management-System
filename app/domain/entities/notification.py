from datetime import datetime
from typing import Optional


class Notification:
    def __init__(
        self,
        id: Optional[int],
        user_id: int,
        title: str,
        message: str,
        item_id: Optional[int] = None,
        claim_id: Optional[int] = None,
        contact_name: Optional[str] = None,
        contact_email: Optional[str] = None,
        is_read: bool = False,
        created_at: Optional[datetime] = None
    ):
        self.id = id
        self.user_id = user_id
        self.title = title
        self.message = message
        self.item_id = item_id
        self.claim_id = claim_id
        self.contact_name = contact_name
        self.contact_email = contact_email
        self.is_read = is_read
        self.created_at = created_at or datetime.utcnow()
