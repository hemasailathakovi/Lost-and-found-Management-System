from typing import Optional
from app.domain.entities.claim import Claim
from app.domain.repositories.claim_repository import ClaimRepository


class CreateClaimUseCase:
    def __init__(self, claim_repository: ClaimRepository):
        self.claim_repository = claim_repository

    def execute(
        self,
        item_id: int,
        claimant_id: int,
        message: Optional[str] = None,
        bill_image_path: Optional[str] = None,
        proof_image_path: Optional[str] = None
    ) -> Claim:
        claim = Claim(
            id=None,
            item_id=item_id,
            claimant_id=claimant_id,
            message=message,
            bill_image_path=bill_image_path,
            proof_image_path=proof_image_path
        )
        
        return self.claim_repository.save(claim)
