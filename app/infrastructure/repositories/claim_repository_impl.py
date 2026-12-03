from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from app.domain.repositories.claim_repository import ClaimRepository
from app.domain.entities.claim import Claim, ClaimStatus
from app.infrastructure.database.models import ClaimModel


class SQLAlchemyClaimRepository(ClaimRepository):
    def __init__(self, db: Session):
        self.db = db

    def save(self, claim: Claim) -> Claim:
        db_claim = ClaimModel(
            item_id=claim.item_id,
            claimant_id=claim.claimant_id,
            status=claim.status,
            message=claim.message,
            bill_image_path=claim.bill_image_path,
            proof_image_path=claim.proof_image_path,
            created_at=claim.created_at,
            verified_at=claim.verified_at
        )
        self.db.add(db_claim)
        self.db.commit()
        self.db.refresh(db_claim)
        return self._to_entity(db_claim)

    def find_by_id(self, claim_id: int) -> Optional[Claim]:
        db_claim = self.db.query(ClaimModel).filter(ClaimModel.id == claim_id).first()
        return self._to_entity(db_claim) if db_claim else None

    def find_all(self) -> List[Claim]:
        db_claims = self.db.query(ClaimModel).all()
        return [self._to_entity(claim) for claim in db_claims]

    def find_by_item_id(self, item_id: int) -> List[Claim]:
        db_claims = self.db.query(ClaimModel).filter(ClaimModel.item_id == item_id).all()
        return [self._to_entity(claim) for claim in db_claims]

    def find_by_claimant_id(self, claimant_id: int) -> List[Claim]:
        db_claims = self.db.query(ClaimModel).filter(ClaimModel.claimant_id == claimant_id).all()
        return [self._to_entity(claim) for claim in db_claims]

    def find_by_status(self, status: ClaimStatus) -> List[Claim]:
        db_claims = self.db.query(ClaimModel).filter(ClaimModel.status == status).all()
        return [self._to_entity(claim) for claim in db_claims]

    def update_status(self, claim_id: int, status: ClaimStatus) -> Optional[Claim]:
        db_claim = self.db.query(ClaimModel).filter(ClaimModel.id == claim_id).first()
        if not db_claim:
            return None
        db_claim.status = status
        if status in [ClaimStatus.APPROVED, ClaimStatus.REJECTED]:
            db_claim.verified_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(db_claim)
        return self._to_entity(db_claim)

    def delete(self, claim_id: int) -> bool:
        db_claim = self.db.query(ClaimModel).filter(ClaimModel.id == claim_id).first()
        if not db_claim:
            return False
        self.db.delete(db_claim)
        self.db.commit()
        return True

    def _to_entity(self, db_claim: ClaimModel) -> Claim:
        return Claim(
            id=db_claim.id,
            item_id=db_claim.item_id,
            claimant_id=db_claim.claimant_id,
            status=db_claim.status,
            message=db_claim.message,
            bill_image_path=db_claim.bill_image_path,
            proof_image_path=db_claim.proof_image_path,
            created_at=db_claim.created_at,
            verified_at=db_claim.verified_at
        )
