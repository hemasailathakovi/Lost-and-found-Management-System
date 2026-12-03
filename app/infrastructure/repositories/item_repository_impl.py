from typing import Optional, List
from sqlalchemy.orm import Session
from app.domain.repositories.item_repository import ItemRepository
from app.domain.entities.item import Item, ItemType, ItemStatus
from app.infrastructure.database.models import ItemModel


class SQLAlchemyItemRepository(ItemRepository):
    def __init__(self, db: Session):
        self.db = db

    def save(self, item: Item) -> Item:
        db_item = ItemModel(
            user_id=item.user_id,
            item_type=item.item_type,
            name=item.name,
            category=item.category,
            description=item.description,
            location=item.location,
            date=item.date,
            image_path=item.image_path,
            embedding=item.embedding,
            status=item.status,
            created_at=item.created_at
        )
        self.db.add(db_item)
        self.db.commit()
        self.db.refresh(db_item)
        return self._to_entity(db_item)

    def find_by_id(self, item_id: int) -> Optional[Item]:
        db_item = self.db.query(ItemModel).filter(ItemModel.id == item_id).first()
        return self._to_entity(db_item) if db_item else None

    def find_all(self) -> List[Item]:
        db_items = self.db.query(ItemModel).all()
        return [self._to_entity(item) for item in db_items]

    def find_by_user_id(self, user_id: int) -> List[Item]:
        db_items = self.db.query(ItemModel).filter(ItemModel.user_id == user_id).all()
        return [self._to_entity(item) for item in db_items]

    def find_by_type(self, item_type: ItemType) -> List[Item]:
        db_items = self.db.query(ItemModel).filter(ItemModel.item_type == item_type).all()
        return [self._to_entity(item) for item in db_items]

    def find_by_category(self, category: str) -> List[Item]:
        db_items = self.db.query(ItemModel).filter(ItemModel.category == category).all()
        return [self._to_entity(item) for item in db_items]

    def find_by_status(self, status: ItemStatus) -> List[Item]:
        db_items = self.db.query(ItemModel).filter(ItemModel.status == status).all()
        return [self._to_entity(item) for item in db_items]

    def delete(self, item_id: int) -> bool:
        db_item = self.db.query(ItemModel).filter(ItemModel.id == item_id).first()
        if not db_item:
            return False
        self.db.delete(db_item)
        self.db.commit()
        return True

    def update_status(self, item_id: int, status: ItemStatus) -> Optional[Item]:
        db_item = self.db.query(ItemModel).filter(ItemModel.id == item_id).first()
        if not db_item:
            return None
        db_item.status = status
        self.db.commit()
        self.db.refresh(db_item)
        return self._to_entity(db_item)

    def update(self, item: Item) -> Item:
        db_item = self.db.query(ItemModel).filter(ItemModel.id == item.id).first()
        if not db_item:
            raise ValueError(f"Item with id {item.id} not found")
        
        db_item.name = item.name
        db_item.category = item.category
        db_item.description = item.description
        db_item.location = item.location
        db_item.date = item.date
        db_item.image_path = item.image_path
        db_item.embedding = item.embedding
        db_item.status = item.status
        
        self.db.commit()
        self.db.refresh(db_item)
        return self._to_entity(db_item)

    def _to_entity(self, db_item: ItemModel) -> Item:
        # Handle JSON embedding for SQLite compatibility
        embedding = db_item.embedding
        if isinstance(embedding, list):
            pass  # Already a list
        else:
            # Convert from JSON to list if needed
            embedding = list(embedding) if embedding else []
        
        return Item(
            id=db_item.id,
            user_id=db_item.user_id,
            item_type=db_item.item_type,
            name=db_item.name,
            category=db_item.category,
            description=db_item.description,
            location=db_item.location,
            date=db_item.date,
            image_path=db_item.image_path,
            embedding=embedding,
            status=db_item.status,
            created_at=db_item.created_at
        )
