from datetime import datetime
from typing import Optional
from app.domain.entities.item import Item, ItemType
from app.domain.repositories.item_repository import ItemRepository
from app.infrastructure.ai.embedding_service import EmbeddingService


class RegisterItemUseCase:
    def __init__(
        self,
        item_repository: ItemRepository,
        embedding_service: EmbeddingService
    ):
        self.item_repository = item_repository
        self.embedding_service = embedding_service

    def execute(
        self,
        user_id: int,
        item_type: ItemType,
        name: str,
        category: str,
        description: str,
        location: str,
        date: datetime,
        image_path: str
    ) -> Item:
        embedding = self.embedding_service.generate_embedding(image_path)
        
        item = Item(
            id=None,
            user_id=user_id,
            item_type=item_type,
            name=name,
            category=category,
            description=description,
            location=location,
            date=date,
            image_path=image_path,
            embedding=embedding
        )
        
        return self.item_repository.save(item)
