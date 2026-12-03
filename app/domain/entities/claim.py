from enum import Enum
from datetime import datetime
from typing import Optional


class ClaimStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class Claim:
    def __init__(
        self,
        id: Optional[int],
        item_id: int,
        claimant_id: int,
        status: ClaimStatus = ClaimStatus.PENDING,
        message: Optional[str] = None,
        bill_image_path: Optional[str] = None,
        proof_image_path: Optional[str] = None,
        created_at: Optional[datetime] = None,
        verified_at: Optional[datetime] = None
    ):
        self.id = id
        self.item_id = item_id
        self.claimant_id = claimant_id
        self.status = status
        self.message = message
        self.bill_image_path = bill_image_path
        self.proof_image_path = proof_image_path
        self.created_at = created_at or datetime.utcnow()
        self.verified_at = verified_at
