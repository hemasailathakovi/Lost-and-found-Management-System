from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.infrastructure.database.database import get_db
from app.infrastructure.repositories.claim_repository_impl import SQLAlchemyClaimRepository
from app.infrastructure.repositories.item_repository_impl import SQLAlchemyItemRepository
from app.application.use_cases.verify_claim import VerifyClaimUseCase
from app.core.exceptions import NotFoundException
from app.presentation.schemas.claim_schema import ClaimResponse, ClaimVerify
from app.presentation.schemas.item_schema import ItemResponse

router = APIRouter(prefix="/api/v1/admin", tags=["Admin"])


@router.get("/items", response_model=List[ItemResponse])
def get_all_items(db: Session = Depends(get_db)):
    item_repo = SQLAlchemyItemRepository(db)
    items = item_repo.find_all()
    return [
        ItemResponse(
            id=item.id,
            user_id=item.user_id,
            item_type=item.item_type,
            name=item.name,
            category=item.category,
            description=item.description,
            location=item.location,
            date=item.date,
            image_path=item.image_path,
            status=item.status,
            created_at=item.created_at
        )
        for item in items
    ]


@router.get("/claims", response_model=List[ClaimResponse])
def get_all_claims(db: Session = Depends(get_db)):
    claim_repo = SQLAlchemyClaimRepository(db)
    claims = claim_repo.find_all()
    return [
        ClaimResponse(
            id=claim.id,
            item_id=claim.item_id,
            claimant_id=claim.claimant_id,
            status=claim.status,
            message=claim.message,
            bill_image_path=claim.bill_image_path,
            proof_image_path=claim.proof_image_path,
            created_at=claim.created_at,
            verified_at=claim.verified_at
        )
        for claim in claims
    ]


from app.infrastructure.repositories.user_repository_impl import SQLAlchemyUserRepository
from app.infrastructure.repositories.notification_repository_impl import SQLAlchemyNotificationRepository


@router.put("/claims/{claim_id}/approve", response_model=ClaimResponse)
def approve_claim(claim_id: int, db: Session = Depends(get_db)):
    claim_repo = SQLAlchemyClaimRepository(db)
    item_repo = SQLAlchemyItemRepository(db)
    user_repo = SQLAlchemyUserRepository(db)
    notification_repo = SQLAlchemyNotificationRepository(db)
    verify_claim_use_case = VerifyClaimUseCase(claim_repo, item_repo, user_repo, notification_repo)
    
    updated_claim = verify_claim_use_case.execute(claim_id, approved=True)
    
    return ClaimResponse(
        id=updated_claim.id,
        item_id=updated_claim.item_id,
        claimant_id=updated_claim.claimant_id,
        status=updated_claim.status,
        message=updated_claim.message,
        bill_image_path=updated_claim.bill_image_path,
        proof_image_path=updated_claim.proof_image_path,
        created_at=updated_claim.created_at,
        verified_at=updated_claim.verified_at
    )


@router.put("/claims/{claim_id}/reject", response_model=ClaimResponse)
def reject_claim(claim_id: int, db: Session = Depends(get_db)):
    claim_repo = SQLAlchemyClaimRepository(db)
    item_repo = SQLAlchemyItemRepository(db)
    user_repo = SQLAlchemyUserRepository(db)
    notification_repo = SQLAlchemyNotificationRepository(db)
    verify_claim_use_case = VerifyClaimUseCase(claim_repo, item_repo, user_repo, notification_repo)
    
    updated_claim = verify_claim_use_case.execute(claim_id, approved=False)
    
    return ClaimResponse(
        id=updated_claim.id,
        item_id=updated_claim.item_id,
        claimant_id=updated_claim.claimant_id,
        status=updated_claim.status,
        message=updated_claim.message,
        bill_image_path=updated_claim.bill_image_path,
        proof_image_path=updated_claim.proof_image_path,
        created_at=updated_claim.created_at,
        verified_at=updated_claim.verified_at
    )


@router.put("/items/{item_id}/returned", response_model=ItemResponse)
def mark_item_returned(item_id: int, db: Session = Depends(get_db)):
    from app.domain.entities.item import ItemStatus
    
    item_repo = SQLAlchemyItemRepository(db)
    updated_item = item_repo.update_status(item_id, ItemStatus.RETURNED)
    
    if not updated_item:
        raise NotFoundException(f"Item with id {item_id} not found")
    
    return ItemResponse(
        id=updated_item.id,
        user_id=updated_item.user_id,
        item_type=updated_item.item_type,
        name=updated_item.name,
        category=updated_item.category,
        description=updated_item.description,
        location=updated_item.location,
        date=updated_item.date,
        image_path=updated_item.image_path,
        status=updated_item.status,
        created_at=updated_item.created_at
    )
