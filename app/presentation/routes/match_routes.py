from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.infrastructure.database.database import get_db
from app.infrastructure.repositories.item_repository_impl import SQLAlchemyItemRepository
from app.application.use_cases.search_matches import SearchMatchesUseCase
from app.application.services.matching_service import MatchingService
from app.infrastructure.ai.clip_embedding_service import CLIPEmbeddingService
from app.presentation.schemas.match_schema import MatchSearchResponse, MatchResult
from app.presentation.schemas.item_schema import ItemResponse
import os
import uuid
from app.core.config import settings

router = APIRouter(prefix="/api/v1/matches", tags=["Matches"])


def get_file_extension(filename: str) -> str:
    return os.path.splitext(filename)[1].lower()


async def save_upload_file(upload_file: UploadFile) -> str:
    file_extension = get_file_extension(upload_file.filename)
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(settings.upload_dir, unique_filename)
    os.makedirs(settings.upload_dir, exist_ok=True)
    
    with open(file_path, "wb") as buffer:
        content = await upload_file.read()
        buffer.write(content)
    
    return file_path


@router.post("/search", response_model=MatchSearchResponse)
async def search_matches(
    image: Optional[UploadFile] = File(None),
    category: Optional[str] = Query(None),
    name: Optional[str] = Query(None),
    top_n: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    item_repo = SQLAlchemyItemRepository(db)
    embedding_service = CLIPEmbeddingService()
    matching_service = MatchingService(embedding_service, item_repo)
    search_matches_use_case = SearchMatchesUseCase(matching_service)
    
    # Determine search type
    image_path = None
    if image:
        image_path = await save_upload_file(image)
    
    matches = search_matches_use_case.execute(
        image_path=image_path,
        category=category,
        name=name,
        top_n=top_n
    )
    
    match_results = []
    for match in matches:
        match_results.append(MatchResult(
            item=ItemResponse(
                id=match["item"].id,
                user_id=match["item"].user_id,
                item_type=match["item"].item_type,
                name=match["item"].name,
                category=match["item"].category,
                description=match["item"].description,
                location=match["item"].location,
                date=match["item"].date,
                image_path=match["item"].image_path,
                status=match["item"].status,
                created_at=match["item"].created_at
            ),
            score=match["score"]
        ))
    
    return MatchSearchResponse(matches=match_results)
