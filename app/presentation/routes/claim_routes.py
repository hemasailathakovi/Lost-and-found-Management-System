from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import uuid
from app.infrastructure.database.database import get_db
from app.infrastructure.repositories.claim_repository_impl import SQLAlchemyClaimRepository
from app.infrastructure.repositories.item_repository_impl import SQLAlchemyItemRepository
from app.application.use_cases.create_claim import CreateClaimUseCase
from app.application.use_cases.verify_claim import VerifyClaimUseCase
from app.core.exceptions import NotFoundException, BadRequestException
from app.presentation.schemas.claim_schema import ClaimCreate, ClaimResponse, ClaimVerify
from app.presentation.routes.auth_routes import get_current_user
from app.domain.entities.user import User
from app.core.config import settings

router = APIRouter(prefix="/api/v1/claims", tags=["Claims"])


def get_file_extension(filename: str) -> str:
    return os.path.splitext(filename)[1].lower()


async def save_claim_file(upload_file: Optional[UploadFile]) -> Optional[str]:
    if not upload_file or not upload_file.filename:
        return None
    file_extension = get_file_extension(upload_file.filename)
    unique_filename = f"claim_{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(settings.upload_dir, unique_filename)
    os.makedirs(settings.upload_dir, exist_ok=True)
    
    with open(file_path, "wb") as buffer:
        content = await upload_file.read()
        buffer.write(content)
    
    return file_path


@router.post("/", response_model=ClaimResponse, status_code=status.HTTP_201_CREATED)
async def create_claim(
    item_id: int = Form(...),
    message: Optional[str] = Form(None),
    bill_image: Optional[UploadFile] = File(None),
    proof_image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    claim_repo = SQLAlchemyClaimRepository(db)
    item_repo = SQLAlchemyItemRepository(db)
    
    item = item_repo.find_by_id(item_id)
    if not item:
        raise NotFoundException(f"Item with id {item_id} not found")
    
    claimant_id = current_user.id if current_user else 1
    
    bill_path = await save_claim_file(bill_image)
    proof_path = await save_claim_file(proof_image)
    
    create_claim_use_case = CreateClaimUseCase(claim_repo)
    new_claim = create_claim_use_case.execute(
        item_id=item_id,
        claimant_id=claimant_id,
        message=message,
        bill_image_path=bill_path,
        proof_image_path=proof_path
    )
    
    return ClaimResponse(
        id=new_claim.id,
        item_id=new_claim.item_id,
        claimant_id=new_claim.claimant_id,
        status=new_claim.status,
        message=new_claim.message,
        bill_image_path=new_claim.bill_image_path,
        proof_image_path=new_claim.proof_image_path,
        created_at=new_claim.created_at,
        verified_at=new_claim.verified_at
    )


@router.get("/", response_model=List[ClaimResponse])
def get_claims(
    claimant_id: Optional[int] = None,
    item_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    claim_repo = SQLAlchemyClaimRepository(db)
    if claimant_id is not None:
        claims = claim_repo.find_by_claimant_id(claimant_id)
    elif item_id is not None:
        claims = claim_repo.find_by_item_id(item_id)
    else:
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


@router.get("/my", response_model=List[ClaimResponse])
def get_my_claims(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    claim_repo = SQLAlchemyClaimRepository(db)
    claimant_id = current_user.id if current_user else 1
    claims = claim_repo.find_by_claimant_id(claimant_id)
    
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


@router.get("/{claim_id}", response_model=ClaimResponse)
def get_claim(claim_id: int, db: Session = Depends(get_db)):
    claim_repo = SQLAlchemyClaimRepository(db)
    claim = claim_repo.find_by_id(claim_id)
    if not claim:
        raise NotFoundException(f"Claim with id {claim_id} not found")
    
    return ClaimResponse(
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
