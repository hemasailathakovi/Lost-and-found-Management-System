from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional, List
from app.infrastructure.database.database import get_db
from app.infrastructure.repositories.item_repository_impl import SQLAlchemyItemRepository
from app.infrastructure.repositories.user_repository_impl import SQLAlchemyUserRepository
from app.application.use_cases.register_item import RegisterItemUseCase
from app.infrastructure.ai.clip_embedding_service import CLIPEmbeddingService
from app.core.exceptions import NotFoundException, BadRequestException
from app.presentation.schemas.item_schema import ItemCreate, ItemUpdate, ItemResponse
from app.domain.entities.item import Item
import os
import uuid
from app.core.config import settings

router = APIRouter(prefix="/api/v1/items", tags=["Items"])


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


from app.presentation.routes.auth_routes import get_current_user
from app.domain.entities.user import User


@router.post("/", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(
    item_type: str = Form(...),
    name: str = Form(...),
    category: str = Form(...),
    description: str = Form(...),
    location: str = Form(...),
    date: str = Form(...),
    user_id: Optional[int] = Form(None),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    from datetime import datetime
    from app.domain.entities.item import ItemType
    
    try:
        item_date = datetime.fromisoformat(date)
    except ValueError:
        raise BadRequestException("Invalid date format. Use ISO format (YYYY-MM-DDTHH:MM:SS)")
    
    try:
        item_type_enum = ItemType(item_type.lower())
    except ValueError:
        raise BadRequestException(f"Invalid item_type. Must be 'lost' or 'found'")
    
    resolved_user_id = current_user.id if current_user else (user_id or 1)
    
    image_path = await save_upload_file(image)
    
    item_repo = SQLAlchemyItemRepository(db)
    embedding_service = CLIPEmbeddingService()
    register_item_use_case = RegisterItemUseCase(item_repo, embedding_service)
    
    new_item = register_item_use_case.execute(
        user_id=resolved_user_id,
        item_type=item_type_enum,
        name=name,
        category=category,
        description=description,
        location=location,
        date=item_date,
        image_path=image_path
    )
    
    return ItemResponse(
        id=new_item.id,
        user_id=new_item.user_id,
        item_type=new_item.item_type,
        name=new_item.name,
        category=new_item.category,
        description=new_item.description,
        location=new_item.location,
        date=new_item.date,
        image_path=new_item.image_path,
        status=new_item.status,
        created_at=new_item.created_at
    )


@router.get("/", response_model=List[ItemResponse])
def get_items(
    user_id: Optional[int] = None,
    item_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    item_repo = SQLAlchemyItemRepository(db)
    if user_id is not None:
        items = item_repo.find_by_user_id(user_id)
    elif item_type is not None:
        from app.domain.entities.item import ItemType
        items = item_repo.find_by_type(ItemType(item_type.lower()))
    else:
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


@router.get("/my", response_model=List[ItemResponse])
def get_my_items(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    item_repo = SQLAlchemyItemRepository(db)
    resolved_user_id = current_user.id if current_user else 1
    items = item_repo.find_by_user_id(resolved_user_id)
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


@router.get("/{item_id}", response_model=ItemResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item_repo = SQLAlchemyItemRepository(db)
    item = item_repo.find_by_id(item_id)
    if not item:
        raise NotFoundException(f"Item with id {item_id} not found")
    
    return ItemResponse(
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


@router.put("/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, item_update: ItemUpdate, db: Session = Depends(get_db)):
    item_repo = SQLAlchemyItemRepository(db)
    item = item_repo.find_by_id(item_id)
    if not item:
        raise NotFoundException(f"Item with id {item_id} not found")
    
    if item_update.name is not None:
        item.name = item_update.name
    if item_update.category is not None:
        item.category = item_update.category
    if item_update.description is not None:
        item.description = item_update.description
    if item_update.location is not None:
        item.location = item_update.location
    if item_update.date is not None:
        item.date = item_update.date
    if item_update.status is not None:
        item.status = item_update.status
    
    updated_item = item_repo.update(item)
    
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


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item_repo = SQLAlchemyItemRepository(db)
    success = item_repo.delete(item_id)
    if not success:
        raise NotFoundException(f"Item with id {item_id} not found")
