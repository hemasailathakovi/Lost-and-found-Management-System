from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.domain.entities.claim import ClaimStatus


class ClaimCreate(BaseModel):
    item_id: int
    message: Optional[str] = None


class ClaimResponse(BaseModel):
    id: Optional[int]
    item_id: int
    claimant_id: int
    status: ClaimStatus
    message: Optional[str]
    bill_image_path: Optional[str] = None
    proof_image_path: Optional[str] = None
    created_at: datetime
    verified_at: Optional[datetime]

    class Config:
        from_attributes = True


class ClaimVerify(BaseModel):
    approved: bool
